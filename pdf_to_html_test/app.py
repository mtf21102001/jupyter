from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import os
import sqlite3
import json
import sys

# Ensure we can import from local modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from extract_tables_with_style import get_html_from_pdf
from parser import process_pdf
from compare import compare_snapshots

app = Flask(__name__)
app.secret_key = "super_secret_key"  # Needed for flash messages

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
DB_NAME = "hotel_automation.db"


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/", methods=["GET", "POST"])
def index():
    html_content = None

    # 1. Fetch hotels for dropdown
    conn = get_db_connection()
    try:
        hotels = conn.execute("SELECT * FROM hotels").fetchall()
    except Exception as e:
        hotels = []
        print(f"DB Error: {e}")
    finally:
        conn.close()

    # Handle Duplicate Submission Prevention (PRG) & Fetch Cached Preview
    preview_file = request.args.get("preview")
    if preview_file:
        conn = get_db_connection()
        try:
            # Get the latest snapshot for this filename and its cached HTML
            row = conn.execute(
                "SELECT html_preview FROM snapshots WHERE original_filename = ? ORDER BY upload_date DESC LIMIT 1",
                (preview_file,),
            ).fetchone()
            if row and row["html_preview"]:
                html_content = row["html_preview"]
            else:
                # Fallback if somehow not in DB (shouldn't happen with new logic)
                file_path = os.path.join(UPLOAD_FOLDER, preview_file)
                if os.path.exists(file_path):
                    html_content = get_html_from_pdf(file_path)
        except Exception as e:
            flash(f"Error fetching preview: {e}")
        finally:
            conn.close()

    if request.method == "POST":
        # ... (rest of the code stays same)
        # File Validation
        if "pdf_file" not in request.files:
            flash("No file part")
            return redirect(request.url)

        file = request.files["pdf_file"]
        if file.filename == "":
            flash("No selected file")
            return redirect(request.url)

        hotel_selection = request.form.get("hotel_id")
        new_hotel_name = request.form.get("new_hotel_name")

        current_hotel_name = ""

        if file:
            # Save file temporarily
            file_path = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(file_path)

            # 2. Handle Hotel Selection / Creation
            if hotel_selection == "new":
                if not new_hotel_name:
                    flash("Please enter a name for the new hotel.")
                    return redirect(request.url)

                # Check if exists
                conn = get_db_connection()
                try:
                    existing = conn.execute(
                        "SELECT * FROM hotels WHERE name = ?", (new_hotel_name,)
                    ).fetchone()
                    if existing:
                        current_hotel_name = new_hotel_name
                        flash(
                            f'Hotel "{new_hotel_name}" already exists. Using existing profile.'
                        )
                    else:
                        # Create new hotel (Default to PDF_COLOR_GRID with basic config)
                        default_config = json.dumps(
                            {
                                "parser": "pdf_grid",
                                "color_map": {"#ff0000": "CLOSED", "default": "OPEN"},
                            }
                        )
                        conn.execute(
                            "INSERT INTO hotels (name, format_type, config_json) VALUES (?, ?, ?)",
                            (new_hotel_name, "PDF_COLOR_GRID", default_config),
                        )
                        conn.commit()
                        current_hotel_name = new_hotel_name
                        flash(f'New hotel "{new_hotel_name}" created successfully!')
                except Exception as e:
                    flash(f"Database Error: {e}")
                finally:
                    conn.close()
            else:
                # Get name from ID
                conn = get_db_connection()
                try:
                    hotel_row = conn.execute(
                        "SELECT name FROM hotels WHERE id = ?", (hotel_selection,)
                    ).fetchone()
                    if hotel_row:
                        current_hotel_name = hotel_row["name"]
                    else:
                        flash("Invalid hotel selection.")
                        return redirect(request.url)
                finally:
                    conn.close()

            # 3. Process & Store in DB
            if current_hotel_name:
                try:
                    process_pdf(file_path, current_hotel_name)
                    flash(
                        f"✅ File processed and stored in Database for {current_hotel_name}!"
                    )
                except Exception as e:
                    flash(f"❌ Error processing PDF: {str(e)}")

            return redirect(url_for("index", preview=file.filename))

    return render_template("index.html", html_content=html_content, hotels=hotels)


@app.route("/history/<int:hotel_id>")
def get_hotel_history(hotel_id):
    conn = get_db_connection()
    snapshots = conn.execute(
        """
        SELECT id, upload_date, original_filename 
        FROM snapshots 
        WHERE hotel_id = ? 
        ORDER BY upload_date DESC
    """,
        (hotel_id,),
    ).fetchall()
    conn.close()

    # Convert Row objects to dicts
    data = [dict(row) for row in snapshots]
    return jsonify(data)


@app.route("/compare", methods=["POST"])
def compare_versions():
    # Expects JSON: {old_id: 1, new_id: 2}
    data = request.json
    old_id = data.get("old_id")
    new_id = data.get("new_id")

    if not old_id or not new_id:
        return jsonify({"error": "Missing snapshot IDs"}), 400

    try:
        # Reuse logic from compare.py
        diff_df = compare_snapshots(old_id, new_id)

        if diff_df.empty:
            return jsonify(
                {
                    "html": '<p class="no-diff">✅ No differences found between these versions.</p>'
                }
            )

        # Add styling classes to dataframe before HTML conversion
        html_table = diff_df.to_html(classes="comparison-table", index=False)

        return jsonify({"html": html_table, "count": len(diff_df)})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.after_request
def add_header(response):
    response.headers["Cache-Control"] = (
        "no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0"
    )
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "-1"
    return response


if __name__ == "__main__":
    app.run(debug=True, port=5000)

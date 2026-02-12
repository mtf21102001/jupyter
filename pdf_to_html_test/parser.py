import sqlite3
import json
import os
import sys
import re
from datetime import datetime
import pdfplumber
from extract_tables_with_style import extract_structured_data, get_html_from_pdf

DB_NAME = "hotel_automation.db"


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def parse_date_traders(date_str):
    # Example format: "01-Feb" or "01- Feb"
    # We assume current year + 1 or logic from filename?
    # For now, simplistic approach: assume 2026 as per file context
    try:
        # cleanup
        clean_str = date_str.replace(" ", "").strip()
        # "01-Feb" -> "01-Feb-2026"
        dt = datetime.strptime(clean_str + "-2026", "%d-%b-%Y")
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        return None


def parse_traders_pdf(pdf_path, hotel_id, config, cursor, snapshot_id):
    color_map = config.get("color_map", {})
    pages_data = extract_structured_data(pdf_path, quiet=True)
    if not pages_data:
        return None

    first_valid_date = None

    for page_num, tables in enumerate(pages_data):
        for table in tables:
            if len(table) < 2:
                continue

            header_row_idx = -1
            date_map = {}

            for r_idx, row in enumerate(table):
                valid_dates = 0
                temp_map = {}
                for c_idx, cell in enumerate(row):
                    txt = cell["text"].strip()
                    # Robust check using regex for "DD-Mon" or "DD Mon"
                    # Matches: 01-Feb, 1 Feb, 01 May, etc.
                    if txt and re.search(
                        r"\d{1,2}[\s-](?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)",
                        txt,
                        re.IGNORECASE,
                    ):
                        dt = parse_date_traders(txt)
                        if dt:
                            valid_dates += 1
                            temp_map[c_idx] = dt

                if valid_dates > 3:
                    header_row_idx = r_idx
                    date_map = temp_map
                    if not first_valid_date and temp_map:
                        first_valid_date = list(temp_map.values())[0]
                    break

            if header_row_idx == -1:
                continue

            for r_idx in range(header_row_idx + 1, len(table)):
                row = table[r_idx]
                room_name = row[0]["text"].replace("\n", " ").strip()
                if not room_name or room_name.lower() in ["room types", "date"]:
                    continue

                for c_idx, cell in enumerate(row):
                    if c_idx not in date_map:
                        continue

                    target_date = date_map[c_idx]
                    bg_color = cell["bg_color"]
                    text = cell["text"]

                    status = "OPEN"
                    raw_val = bg_color if bg_color else text

                    if bg_color and bg_color.lower() in color_map:
                        status = color_map[bg_color.lower()]
                    elif text in color_map:
                        status = color_map[text]
                    elif bg_color is None:
                        status = "OPEN"

                    cursor.execute(
                        """
                    INSERT INTO availability (snapshot_id, room_type, date, status, raw_value)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                        (snapshot_id, room_name, target_date, status, raw_val),
                    )
    return first_valid_date


def parse_shangri_la_pdf(pdf_path, hotel_id, config, cursor, snapshot_id):
    # configured specifically for Shangri-La layout
    # Needs text extraction for Month context
    month_year_str = None

    with pdfplumber.open(pdf_path) as pdf:
        text = pdf.pages[0].extract_text()
        # Find Month-Year (e.g. Feb-26)
        match = re.search(
            r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)-(\d{2})", text
        )
        if match:
            month_year_str = match.group(0)  # "Feb-26"

    if not month_year_str:
        print("Could not find Month-Year in Shangri-La PDF text.")
        return None

    # Parse base date (use 1st of month)
    try:
        base_date_obj = datetime.strptime(month_year_str, "%b-%y")
    except ValueError:
        print(f"Invalid date format found: {month_year_str}")
        return None

    pages_data = extract_structured_data(pdf_path, quiet=True)
    if not pages_data:
        return None

    first_valid_date = None

    for page_num, tables in enumerate(pages_data):
        for table in tables:
            # Strategies for finding header: Look for row with "01", "02"...
            header_row_idx = -1
            date_col_map = {}  # col_index -> full_date_string (YYYY-MM-DD)

            for r_idx, row in enumerate(table):
                # check if row has multiple sequential numbers
                nums_found = 0
                temp_map = {}
                for c_idx, cell in enumerate(row):
                    txt = cell["text"].strip()
                    if txt.isdigit() and 1 <= int(txt) <= 31:
                        # Construct date
                        day = int(txt)
                        try:
                            # Use base_date_obj year and month
                            dt = base_date_obj.replace(day=day)
                            date_str = dt.strftime("%Y-%m-%d")
                            temp_map[c_idx] = date_str
                            nums_found += 1
                        except ValueError:
                            pass  # invalid day for month

                if nums_found > 5:  # Threshold for header row
                    header_row_idx = r_idx
                    date_col_map = temp_map
                    if not first_valid_date and temp_map:
                        # sort and pick first
                        sorted_dates = sorted(temp_map.values())
                        first_valid_date = sorted_dates[0]
                    break

            if header_row_idx == -1:
                continue

            # Extract Data
            for r_idx in range(header_row_idx + 1, len(table)):
                row = table[r_idx]

                # Check Room Name column (Index 1 based on inspection)
                if len(row) < 2:
                    continue

                # Try index 1 first as per inspection
                room_name = row[1]["text"].strip()
                if not room_name or room_name.lower() in ["room category", "all"]:
                    # check index 0 fallback? No, index 0 was 'ALL' or empty
                    room_name = row[0]["text"].strip()  # fallback
                    if not room_name or room_name.lower() in ["room category"]:
                        continue

                for c_idx, cell in enumerate(row):
                    if c_idx not in date_col_map:
                        continue

                    target_date = date_col_map[c_idx]
                    text = cell["text"].strip().upper()

                    # Mapping
                    status = "OPEN"
                    if text == "X":
                        status = "CLOSED"
                    elif text == "C":  # generic closed
                        status = "CLOSED"

                    cursor.execute(
                        """
                    INSERT INTO availability (snapshot_id, room_type, date, status, raw_value)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                        (snapshot_id, room_name, target_date, status, text),
                    )

    return first_valid_date


def process_pdf(pdf_path, hotel_name="Traders Hotel Kuala Lumpur"):
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Get Hotel Config
    cursor.execute("SELECT * FROM hotels WHERE name = ?", (hotel_name,))
    hotel = cursor.fetchone()
    if not hotel:
        print(f"Hotel '{hotel_name}' not found in DB.")
        conn.close()
        return

    hotel_id = hotel["id"]
    format_type = hotel["format_type"]
    config = json.loads(hotel["config_json"])

    print(f"Processing '{os.path.basename(pdf_path)}' for '{hotel_name}'...")

    # 2. Extract Data once
    pages_data = extract_structured_data(pdf_path, quiet=True)
    if not pages_data:
        print("No data extracted.")
        return

    # 3. Generate HTML Preview once
    html_preview = get_html_from_pdf(pdf_path)

    # 4. Create Snapshot & Store Raw data & HTML Preview
    filename = os.path.basename(pdf_path)
    raw_json = json.dumps(pages_data)

    cursor.execute(
        """
        INSERT INTO snapshots (hotel_id, original_filename, checkin_date, json_data, html_preview) 
        VALUES (?, ?, ?, ?, ?)
        """,
        (hotel_id, filename, "2026-01-01", raw_json, html_preview),
    )
    snapshot_id = cursor.lastrowid

    try:
        checkin_date = None
        if format_type == "PDF_SHANGRI_LA":
            checkin_date = parse_shangri_la_pdf(
                pdf_path, hotel_id, config, cursor, snapshot_id
            )
        else:
            # Default to Traders / Color Grid
            checkin_date = parse_traders_pdf(
                pdf_path, hotel_id, config, cursor, snapshot_id
            )

        if checkin_date:
            cursor.execute(
                "UPDATE snapshots SET checkin_date = ? WHERE id = ?",
                (checkin_date, snapshot_id),
            )

        conn.commit()
    except Exception as e:
        print(f"Error during parsing: {e}")
        conn.rollback()
    finally:
        conn.close()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        pdf_file = sys.argv[1]
    else:
        pdf_file = r"d:\Z-programs\Stop Sales Automation\pdfToJson\incoming\2026_WSL_Close_Out_as_of_200126.pdf"

    process_pdf(pdf_file)

import sqlite3
import sys
import pandas as pd
from parser import process_pdf

DB_NAME = "hotel_automation.db"


def get_latest_two_snapshots(hotel_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, upload_date, original_filename 
        FROM snapshots 
        WHERE hotel_id = ? 
        ORDER BY upload_date DESC 
        LIMIT 2
    """,
        (hotel_id,),
    )
    snapshots = cursor.fetchall()
    conn.close()
    return snapshots


def compare_snapshots(old_snap_id, new_snap_id):
    conn = sqlite3.connect(DB_NAME)

    query = """
    SELECT 
        New.room_type, 
        New.date, 
        Old.status AS old_status, 
        New.status AS new_status
    FROM availability New
    JOIN availability Old 
        ON New.room_type = Old.room_type 
        AND New.date = Old.date
    WHERE 
        New.snapshot_id = ? 
        AND Old.snapshot_id = ?
        AND New.status != Old.status
    ORDER BY New.date
    """

    # Using pandas for pretty printing
    diff_df = pd.read_sql_query(query, conn, params=(new_snap_id, old_snap_id))
    conn.close()
    return diff_df


def run_pipeline(pdf_path, hotel_name="Traders Hotel Kuala Lumpur"):
    # 1. Ingest the NEW file (this creates a new snapshot)
    print(f"--- Ingesting New File: {pdf_path} ---")
    process_pdf(pdf_path, hotel_name)

    # 2. Get Hotel ID
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM hotels WHERE name = ?", (hotel_name,))
    hotel = cursor.fetchone()
    conn.close()

    if not hotel:
        print("Hotel not found.")
        return

    hotel_id = hotel[0]

    # 3. Find the last two snapshots
    snapshots = get_latest_two_snapshots(hotel_id)

    if len(snapshots) < 2:
        print("Not enough snapshots to compare. Matches need 2 files.")
        print(f"Current Snapshots: {len(snapshots)}")
        return

    new_snap = snapshots[0]
    old_snap = snapshots[1]

    print(f"\n--- Comparing Snapshots ---")
    print(f"NEW: ID {new_snap[0]} ({new_snap[2]}) @ {new_snap[1]}")
    print(f"OLD: ID {old_snap[0]} ({old_snap[2]}) @ {old_snap[1]}")

    # 4. Compare
    diff = compare_snapshots(old_snap[0], new_snap[0])

    if diff.empty:
        print("\n✅ No differences found. Statuses are identical.")
    else:
        print(f"\n⚠️ Found {len(diff)} differences!")
        print(diff.to_string(index=False))

        # Determine "Actionable" changes
        newly_closed = diff[diff["new_status"] == "CLOSED"]
        newly_opened = diff[diff["new_status"] == "OPEN"]

        if not newly_closed.empty:
            print("\n🔴 NEWLY CLOSED (Action Required):")
            print(newly_closed[["room_type", "date"]].head())

        if not newly_opened.empty:
            print("\n🟢 NEWLY OPENED:")
            print(newly_opened[["room_type", "date"]].head())


if __name__ == "__main__":
    if len(sys.argv) > 1:
        pdf_file = sys.argv[1]
    else:
        # Default for testing
        pdf_file = r"d:\Z-programs\Stop Sales Automation\pdfToJson\incoming\2026_WSL_Close_Out_as_of_200126.pdf"

    run_pipeline(pdf_file)

import sqlite3
import pandas as pd

DB_NAME = "hotel_automation.db"


def verify():
    conn = sqlite3.connect(DB_NAME)

    print("\n--- Snapshots ---")
    try:
        snapshots = pd.read_sql_query("SELECT * FROM snapshots", conn)
        print(snapshots)
    except Exception as e:
        print(f"Error reading snapshots: {e}")

    print("\n--- Availability Summary ---")
    try:
        # Check counts by status
        summary = pd.read_sql_query(
            "SELECT status, count(*) as count FROM availability GROUP BY status", conn
        )
        print(summary)

        # Check first few rows
        print("\n--- First 5 Rows ---")
        first_rows = pd.read_sql_query("SELECT * FROM availability LIMIT 5", conn)
        print(first_rows)

    except Exception as e:
        print(f"Error reading availability: {e}")

    conn.close()


if __name__ == "__main__":
    verify()

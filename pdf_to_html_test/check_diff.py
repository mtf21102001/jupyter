import sqlite3
import pandas as pd
from compare import compare_snapshots

DB_NAME = "hotel_automation.db"


def check_snapshots(id1, id2):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # Get Metadata
    c.execute(
        "SELECT id, original_filename, upload_date FROM snapshots WHERE id IN (?, ?)",
        (id1, id2),
    )
    rows = c.fetchall()
    conn.close()

    if len(rows) < 2:
        print(f"Error: Could not find both IDs {id1} and {id2}")
        return

    s1 = rows[0]
    s2 = rows[1]

    print(f"--- Snapshot {s1[0]} ---")
    print(f"File: {s1[1]}")
    print(f"Time: {s1[2]}")

    print(f"\n--- Snapshot {s2[0]} ---")
    print(f"File: {s2[1]}")
    print(f"Time: {s2[2]}")

    if s1[1] == s2[1]:
        print("\n⚠️  WARNING: FILENAMES ARE IDENTICAL!")
    else:
        print("\n✅ Filenames are different.")

    # Compare Content
    print(f"\nComparing content of {id1} vs {id2}...")
    try:
        # compare_snapshots(old, new) -> so smaller ID is old
        old_id = min(id1, id2)
        new_id = max(id1, id2)

        diff = compare_snapshots(old_id, new_id)

        if diff.empty:
            print("\n✅ RESULT: CONTENT IS IDENTICAL (No differences found).")
            print("This confirms it is likely a duplicate upload.")
        else:
            print(f"\n⚠️ RESULT: FOUND {len(diff)} DIFFERENCES.")
            print(diff.to_string(index=False))

    except Exception as e:
        print(f"Error comparing: {e}")


if __name__ == "__main__":
    check_snapshots(6, 7)

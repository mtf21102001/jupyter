import os
import glob
from parser import process_pdf
import sqlite3

UPLOAD_DIR = "uploads"

# Mapping logic based on filename patterns
mappings = {
    "*Traders*": "Traders Hotel Kuala Lumpur",
    "*Golden Sands*": "Shangri-La Golden Sands",
    "*Rasa Sayang*": "Shangri-La Rasa Sayang",
}


def reprocess():
    print("--- Starting Full Re-processing ---")

    # Optional: Clear tables first for a clean state
    conn = sqlite3.connect("hotel_automation.db")
    # conn.execute("DELETE FROM availability")
    # conn.execute("DELETE FROM snapshots")
    # conn.commit()
    # conn.close()

    for pattern, hotel_name in mappings.items():
        files = glob.glob(os.path.join(UPLOAD_DIR, pattern + ".pdf"))
        print(f"Found {len(files)} files for {hotel_name}")
        for f in files:
            try:
                process_pdf(f, hotel_name)
            except Exception as e:
                print(f"Error processing {f}: {e}")

    print("\n--- Re-processing Complete ---")


if __name__ == "__main__":
    reprocess()

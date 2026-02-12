import json
import sys
import os
import calendar
from datetime import datetime


def partition_data(filepath, hotel_name, start_month, start_year):
    if not os.path.exists(filepath):
        print(f"Error: File '{filepath}' not found.")
        return

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, list):
            print("Error: JSON format is not a list of pages.")
            return

        # Create root folder for the hotel
        # Replace spaces or special characters in hotel name for folder safety
        safe_hotel_name = "".join(
            [c if c.isalnum() or c in " _-" else "_" for c in hotel_name]
        ).strip()
        hotel_root = os.path.join(os.getcwd(), safe_hotel_name)

        # User requested a folder for the files inside the hotel folder
        files_dir = os.path.join(hotel_root, "MonthlyReports")

        os.makedirs(files_dir, exist_ok=True)

        print(f"\nProcessing {len(data)} pages for hotel: {hotel_name}")
        print(f"Output directory: {files_dir}\n")

        current_month = start_month
        current_year = start_year

        for p_idx, page_data in enumerate(data):
            month_name = calendar.month_name[current_month]
            # Filename format: 01-February-2026.json
            filename = f"{p_idx + 1:02d}-{month_name}-{current_year}.json"
            file_path = os.path.join(files_dir, filename)

            with open(file_path, "w", encoding="utf-8") as out:
                json.dump(page_data, out, indent=2)

            print(f"Saved: {filename}")

            # Increment month
            current_month += 1
            if current_month > 12:
                current_month = 1
                current_year += 1

        print(f"\nSuccessfully partitioned into {len(data)} files.")

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Partition JSON dump into monthly files by hotel."
    )
    parser.add_argument("file", help="Path to the JSON dump file")
    parser.add_argument(
        "--hotel", required=True, help="Hotel Name (used for folder creation)"
    )
    parser.add_argument(
        "--start", required=True, help="Starting month and year (MM-YYYY)"
    )

    args = parser.parse_args()

    try:
        m, y = map(int, args.start.split("-"))
    except ValueError:
        print("Invalid start format. Use MM-YYYY (e.g., 02-2026).")
        sys.exit(1)

    partition_data(args.file, args.hotel, m, y)

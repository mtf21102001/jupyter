import json
import sys
import os
import calendar
from datetime import datetime


def count_pages(filepath, start_month=None, start_year=None):
    if not os.path.exists(filepath):
        print(f"Error: File '{filepath}' not found.")
        return

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, list):
            print("Error: JSON format is not a list of pages.")
            return

        page_count = len(data)
        print(f"\nFile: {os.path.basename(filepath)}")
        print(f"Total Pages: {page_count}\n")

        if start_month is None or start_year is None:
            print("--- Monthly Mapping ---")
            val = input("Enter start month and year (MM-YYYY), e.g., 02-2026: ").strip()
            try:
                start_month, start_year = map(int, val.split("-"))
            except ValueError:
                print("Invalid format. Skipping detailed mapping.")
                return

        current_month = start_month
        current_year = start_year

        print(
            f"\n{'Page':<8} | {'Month':<20} | {'Expected Days':<15} | {'Columns Found'}"
        )
        print("-" * 70)

        for p_idx, page in enumerate(data):
            month_name = calendar.month_name[current_month]
            days_in_month = calendar.monthrange(current_year, current_month)[1]

            # Estimate columns from the first table's data rows
            cols_found = 0
            if len(page) > 0 and len(page[0]) > 0:
                for row in page[0]:
                    if not isinstance(row, list):
                        continue
                    if len(row) == 0:
                        continue
                    txt = row[0].get("text", "").strip()
                    # Look for rows that look like room types
                    if any(
                        key in txt for key in ["Deluxe", "Superior", "Suite", "Family"]
                    ):
                        cols_found = len(row)
                        break

            print(
                f"{p_idx:<8} | {month_name + ' ' + str(current_year):<20} | {days_in_month:<15} | {cols_found}"
            )

            # Increment month
            current_month += 1
            if current_month > 12:
                current_month = 1
                current_year += 1

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Count pages and map months in JSON dump."
    )
    parser.add_argument(
        "file",
        nargs="?",
        default=r"d:\Z-programs\jupyter\pdf_to_html_test\raw_data_dump8.json",
        help="Path to JSON file",
    )
    parser.add_argument("--start", help="Starting month and year in MM-YYYY format")

    args = parser.parse_args()

    m, y = None, None
    if args.start:
        try:
            m, y = map(int, args.start.split("-"))
        except ValueError:
            print("Invalid start format. Use MM-YYYY.")
            sys.exit(1)

    count_pages(args.file, start_month=m, start_year=y)

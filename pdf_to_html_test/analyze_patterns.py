import sys
import os
from extract_tables_with_style import extract_structured_data

pdf_path = r"D:\Z-programs\jupyter\pdf_to_html_test\uploads\Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 290126.pdf"

print("--- ANALYZING PATTERNS: MONTHS & ROOMS ---")

# 1. Get Data
try:
    pages_data = extract_structured_data(pdf_path, quiet=True)
except Exception as e:
    print(f"Error: {e}")
    exit()

unique_months = []
unique_rooms = []

# known month names to detect header rows
MONTH_NAMES = [
    "JANUARY",
    "FEBRUARY",
    "MARCH",
    "APRIL",
    "MAY",
    "JUNE",
    "JULY",
    "AUGUST",
    "SEPTEMBER",
    "OCTOBER",
    "NOVEMBER",
    "DECEMBER",
    "JAN",
    "FEB",
    "MAR",
    "APR",
    "JUN",
    "JUL",
    "AUG",
    "SEP",
    "OCT",
    "NOV",
    "DEC",
]

print(f"\nScanning {len(pages_data)} Pages...\n")

for p_idx, page in enumerate(pages_data):
    for t_idx, table in enumerate(page):
        # Check first 5 rows for Header (Months)
        for r_idx, row in enumerate(table[:5]):
            # Check distinct texts in this row
            row_texts = [
                cell["text"].upper().strip() for cell in row if cell["text"].strip()
            ]

            # If row contains month names, it's a Header Row
            found_months = [m for m in row_texts if m in MONTH_NAMES]
            if found_months:
                print(
                    f"[Page {p_idx + 1} | Header Found at Row {r_idx}] -> Months: {found_months}"
                )
                for m in found_months:
                    if m not in unique_months:
                        unique_months.append(m)

        # Check First Column for Room Names (usually starting after headers)
        # Heuristic: Text in Col 0, but Col 1 is empty or has status?
        for r_idx, row in enumerate(table):
            first_col = row[0]["text"].strip()
            if not first_col:
                continue

            # Skip if it's a month or day name
            if first_col.upper() in MONTH_NAMES:
                continue
            if first_col.upper() in ["SAT", "SUN", "MON", "TUE", "WED", "THU", "FRI"]:
                continue
            if "CLOSE TODAY" in first_col.upper():
                continue
            if "OPEN TODAY" in first_col.upper():
                continue

            # If it looks like a room name (longest string, not a date)
            if len(first_col) > 4 and not any(char.isdigit() for char in first_col):
                if first_col not in unique_rooms:
                    unique_rooms.append(first_col)

print("\n---------------- RESULTS ----------------")
print(f"🔹 DETECTED MONTH PATTERN ({len(unique_months)} found):")
print(unique_months)

print(f"\n🔹 DETECTED ROOM PATTERN ({len(unique_rooms)} found):")
for r in unique_rooms:
    print(f" - {r}")

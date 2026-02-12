import json
from collections import defaultdict
import re

# Load raw dump
with open("raw_data_dump.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# The raw dump structure is a bit flat or specific to the parser.
# Let's assume we can reconstruct the order.
# Actually, universal_comparison.py produces a map content.
# Let's reuse normalize_pdf_data logic to get the stream and then group by month.

import sys
import os

sys.path.append(os.getcwd())
from universal_comparison import normalize_pdf_data, parse_date

# We need to run extraction again or use the map if we can derive order.
# The map key is (Room, Date). It doesn't preserve "Row Order" explicitly.
# But normalize_pdf_data reads in order.

# Let's create a specialized "Structure Analyzer"
from universal_comparison import extract_structured_data


def analyze_structure(pdf_path):
    print(f"Analyzing: {os.path.basename(pdf_path)}")
    normalized_map = normalize_pdf_data(pdf_path)

    # We need to reconstruct the "Sequence per Month"
    # Group dates by month
    # This is tricky because normalized_map flattens everything.
    # We need the RAW stream.

    # Let's just use the raw text extraction sequence logic from normalize_pdf_data
    # but instead of making a map, we build "Month Lists".

    pages_data = extract_structured_data(pdf_path, quiet=True)
    all_rows = []
    for page in pages_data:
        for table in page:
            all_rows.extend(table)

    months_structure = defaultdict(list)
    current_month = "Unknown"

    last_seen_date = None

    for row in all_rows:
        # Detect Date/Month context
        # Simplified detection: look for date strings in header
        found_dates = []
        for cell in row:
            d = parse_date(cell["text"].strip())
            if d:
                found_dates.append(d)

        if len(found_dates) > 3:
            # Context Switch - New Month (roughly)
            # Pick the first date to identify month
            first_date = found_dates[0]  # YYYY-MM-DD
            year, mon, day = first_date.split("-")
            current_month = f"{year}-{mon}"
            # print(f"--- Switch to Month: {current_month} ---")
            continue

        # Valid Room Detection (Reuse logic)
        raw_text = row[0]["text"].strip()
        room_name = raw_text
        # Clean suffixes
        for m in [
            "January",
            "February",
            "March",
            "April",
            "May",
            "June",
            "July",
            "August",
            "September",
            "October",
            "November",
            "December",
            "Jan",
            "Feb",
            "Mar",
            "Apr",
            "Jun",
            "Jul",
            "Aug",
            "Sep",
            "Oct",
            "Nov",
            "Dec",
        ]:
            if room_name.lower().endswith(m.lower()):
                room_name = room_name[: -len(m)].strip()
                break

        if (
            not room_name
            or len(room_name) < 3
            or room_name.upper()
            in [
                "DATE",
                "DAY",
                "ROOM TYPE",
                "OPEN TODAY",
                "CLOSE TODAY",
                "CLOSED",
                "BLACK OUT DATE",
                "SAT",
                "SUN",
                "MON",
                "TUE",
                "WED",
                "THU",
                "FRI",
            ]
        ):
            continue

        if any(
            m == room_name.upper()
            for m in [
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
            ]
        ):
            continue

        # Append to current month structure
        if room_name not in months_structure[current_month]:
            months_structure[current_month].append(room_name)

    # Print Comparison
    print("\n--- Room Sequence per Month ---")
    month_keys = sorted(months_structure.keys())

    # Reference: Take the most common length? Or just Jan?
    # Let's print side by side
    max_len = max(len(v) for v in months_structure.values()) if months_structure else 0

    print(f"{'Index':<5} | {'Month':<10} | {'Room Name'}")
    print("-" * 50)

    for m in month_keys:
        rooms = months_structure[m]
        print(f"--- {m} ({len(rooms)} rooms) ---")
        for i, r in enumerate(rooms):
            print(f"{i:<5} | {r}")


if __name__ == "__main__":
    base_dir = r"D:\Z-programs\jupyter\pdf_to_html_test\uploads"
    f_old = os.path.join(
        base_dir, "Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 290126.pdf"
    )
    analyze_structure(f_old)

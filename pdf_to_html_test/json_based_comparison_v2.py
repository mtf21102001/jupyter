import json
import re
import ast
import os
import sys
from datetime import datetime
from collections import defaultdict

# --- Configuration & Patterns ---
DATE_FOOTER_PATTERNS = [r"Updated as of:", r"as of email date", r"as of:"]

CLOSED_COLORS = ["#ff0000", "#808080"]
# Peach color observed in some dumps for closed cells
CLOSED_COLOR_EXTENDED = ["#fbd4b3"]


def log(msg):
    print(f"[*] {msg}")


def load_from_dump(filepath):
    """Loads JSON or Python literal data."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        pass

    # Fallback for Python literal format
    if "pages_data =" in content:
        _, data_str = content.split("pages_data =", 1)
        data_str = data_str.strip()
    else:
        idx = content.find("[")
        if idx != -1:
            data_str = content[idx:]
        else:
            raise ValueError(f"Could not find list data in {filepath}")

    return ast.literal_eval(data_str)


def extract_date_from_row(row):
    """Attempts to find a date in a row's text."""
    row_text = " ".join([c.get("text", "") for c in row])

    # Check for patterns
    is_date_row = False
    for pattern in DATE_FOOTER_PATTERNS:
        if re.search(pattern, row_text, re.IGNORECASE):
            is_date_row = True
            break

    if is_date_row or True:  # Try regex regardless if pattern array is small
        for cell in row:
            txt = cell.get("text", "").strip()
            # Match 1-Feb-26 or 01-Feb-2026
            match = re.search(r"(\d{1,2})-([A-Za-z]{3})-(\d{2,4})", txt)
            if match:
                day, mon_str, year_str = match.groups()
                try:
                    y = int(year_str)
                    if y < 100:
                        y += 2000
                    dt = datetime.strptime(f"{mon_str}", "%b")
                    return y, dt.month
                except ValueError:
                    pass
    return None, None


def process_file(filepath):
    data = load_from_dump(filepath)
    rooms_data = defaultdict(dict)

    # Pre-scan for ALL dates in the file to find the "base" month
    file_dates = []
    for page in data:
        for table in page:
            for row in table:
                y, m = extract_date_from_row(row)
                if y:
                    file_dates.append((y, m))

    # Use the first found date as default, or 2026-02
    base_year, base_month = file_dates[0] if file_dates else (2026, 2)
    log(
        f"Detected Base Period for {os.path.basename(filepath)}: {base_year}-{base_month:02d}"
    )

    for p_idx, page in enumerate(data):
        # We also try to detect if a specific page has a different month
        page_year, page_month = base_year, base_month
        for table in page:
            for row in table:
                y, m = extract_date_from_row(row)
                if y:
                    page_year, page_month = y, m

        for t_idx, table in enumerate(page):
            # Check if this table has its own date label
            table_year, table_month = page_year, page_month
            header_row_idx = -1

            for r_idx, row in enumerate(table):
                y, m = extract_date_from_row(row)
                if y:
                    table_year, table_month = y, m

                row_text = " ".join([c.get("text", "") for c in row])
                if "Applicable Rate" in row_text or "Code" in row_text:
                    header_row_idx = r_idx

            if header_row_idx == -1:
                continue

            # Process data rows
            for r_idx in range(header_row_idx + 1, len(table)):
                row = table[r_idx]
                if not row:
                    continue

                raw_txt = row[0].get("text", "").strip()
                if not raw_txt or raw_txt in ["2", "3", "Code"]:
                    continue

                clean_name = raw_txt
                if clean_name.startswith("Code "):
                    clean_name = clean_name.replace("Code ", "", 1).strip()

                for c_idx in range(1, len(row)):
                    day = c_idx
                    try:
                        date_str = f"{table_year}-{table_month:02d}-{day:02d}"
                        datetime.strptime(date_str, "%Y-%m-%d")

                        status = "CLOSED" if is_closed(row[c_idx]) else "OPEN"
                        rooms_data[clean_name][date_str] = status
                    except ValueError:
                        continue

    return rooms_data


def parse_base_date(data):
    """
    Scans for patterns like 'Updated as of:' and extracts the date from nearby.
    """
    for page in data:
        for table in page:
            for row in table:
                row_text = " ".join([c.get("text", "") for c in row])

                # Check if any of our patterns are in this row
                match_header = False
                for pattern in DATE_FOOTER_PATTERNS:
                    if re.search(pattern, row_text, re.IGNORECASE):
                        match_header = True
                        break

                if match_header:
                    # Look for date in the same row
                    for cell in row:
                        txt = cell.get("text", "").strip()
                        # e.g., '4-Feb-26', '23-Jan-26'
                        match = re.search(r"(\d{1,2})-([A-Za-z]{3})-(\d{2,4})", txt)
                        if match:
                            day, mon_str, year_str = match.groups()
                            try:
                                y = int(year_str)
                                if y < 100:
                                    y += 2000
                                dt = datetime.strptime(f"{mon_str}", "%b")
                                return y, dt.month
                            except ValueError:
                                pass
    return None, None


def normalize_room_name(name):
    if not name:
        return ""
    return re.sub(r"\s+", " ", name).strip().lower()


def is_closed(cell):
    """Determines if a cell is CLOSED based on text or color."""
    txt = cell.get("text", "").strip().upper()
    bg = cell.get("bg_color", "").lower() if cell.get("bg_color") else ""

    # 1. Text 'X' or 'X X' means closed
    if "X" in txt:
        return True

    # 2. Specific background colors
    if bg in CLOSED_COLORS or bg in CLOSED_COLOR_EXTENDED:
        return True

    return False


def compare_data(old_map, new_map):
    all_rooms = set(old_map.keys()) | set(new_map.keys())
    differences = []

    for room in sorted(all_rooms):
        old_dates = old_map.get(room, {})
        new_dates = new_map.get(room, {})

        # Only compare overlapping dates or all dates in new?
        # The user said: "لو الملفين شهرين مختلفين... يطلع الشهر الجديد بالكامل"
        # However, for a delta report, we usually want changes.
        # If months are different, we'll just list the status in the NEW file.

        # We'll identify all dates present in the NEW map for this room
        for date_str, new_status in sorted(new_dates.items()):
            old_status = old_dates.get(date_str)

            if old_status is None:
                # This date wasn't in the old file (different month)
                # For now, let's treat it as a status report if it's CLOSED
                if new_status == "CLOSED":
                    differences.append(
                        {
                            "room": room,
                            "date": date_str,
                            "change": "Reported Closed",
                            "status": "CLOSED",
                        }
                    )
            elif old_status != new_status:
                # Actual change in status for the same date
                change_type = (
                    "Newly Closed" if new_status == "CLOSED" else "Newly Opened"
                )
                differences.append(
                    {
                        "room": room,
                        "date": date_str,
                        "change": change_type,
                        "old": old_status,
                        "new": new_status,
                    }
                )

    return differences


def summarize_diffs(diffs):
    counts = defaultdict(int)
    for d in diffs:
        counts[d["change"]] += 1

    print("\n" + "=" * 30)
    print("      COMPARISON SUMMARY")
    print("=" * 30)
    for ctype, count in counts.items():
        print(f" {ctype:18}: {count}")
    print("=" * 30)


def main():
    if len(sys.argv) < 3:
        print("Usage: python json_based_comparison_v2.py <old.json> <new.json>")
        return

    old_file = sys.argv[1]
    new_file = sys.argv[2]

    log(f"Processing OLD: {old_file}")
    old_data_map = process_file(old_file)

    log(f"Processing NEW: {new_file}")
    new_data_map = process_file(new_file)

    log("Comparing data...")
    diffs = compare_data(old_data_map, new_data_map)

    report_file = "difference_report_v2.json"
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(diffs, f, indent=4)

    summarize_diffs(diffs)
    log(f"Comparison complete. Found {len(diffs)} differences/entries.")
    log(f"Report saved to {report_file}")


if __name__ == "__main__":
    main()

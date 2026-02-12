import os
import re
from datetime import datetime
from collections import defaultdict, Counter
import ast
import sys
from extract_tables_with_style import extract_structured_data


def log(msg):
    print(f"[LOG] {msg}")


def normalize_room_name(name):
    """
    Normalizes room names to ensure consistent matching.
    e.g., "Deluxe Room (King Bed)" -> "DELUXE ROOM KING BED"
    """
    if not name:
        return ""
    # Remove dates associated with the room name in headers (e.g. "January Deluxe Room")
    name = re.sub(
        r"^(January|February|March|April|May|June|July|August|September|October|November|December)\s+",
        "",
        name,
        flags=re.IGNORECASE,
    )
    name = name.upper()
    name = re.sub(r"[^A-Z0-9]", " ", name)
    name = " ".join(name.split())
    return name


def parse_dates(text):
    """
    Parses dates like '01-Feb' into ['2026-02-01'].
    Handles merged dates like '01-Aug 02-Aug' -> ['2026-08-01', '2026-08-02'].
    Assumes year 2026.
    """
    if not text:
        return []
    text = text.strip()

    # Regex to find all DD-Mon patterns
    matches = re.findall(r"(\d{1,2})-([A-Za-z]{3})", text)
    valid_dates = []

    for day, mon_str in matches:
        try:
            dt = datetime.strptime(f"{day}-{mon_str}-2026", "%d-%b-%Y")
            valid_dates.append(dt.strftime("%Y-%m-%d"))
        except ValueError:
            pass

    return valid_dates


def parse_status(cell):
    """
    Determines status from cell.
    Returns: 'Closed', 'Open', or None
    """
    text = cell.get("text", "").strip().upper()
    bg = cell.get("bg_color")

    # Red background OR 'X' -> Closed
    if bg == "#ff0000" or text == "X":
        return "Closed"

    # Check explicitly for "Open" signals if necessary
    # Usually empty or None bg means Open in these reports
    # But strictly, we only care about Stop Sales (Closed)
    return "Open"


def process_raw_data_to_map(pages_data):
    """
    Converts the raw nested list structure into a flat map:
    {(NormalizedRoom, DateString): Status}
    """
    data_map = {}

    # State tracking
    current_date_map = {}  # Col Index -> Date String
    current_month_context = None

    total_rows = 0
    headers_found = 0

    for page in pages_data:
        for table in page:
            for row in table:
                total_rows += 1

                # 1. Analyze Row for Dates (Header Detection)
                row_date_map = {}  # Col Index -> List of Date Strings
                found_dates = []

                for idx, cell in enumerate(row):
                    txt = cell.get("text", "")
                    dates = parse_dates(txt)
                    if txt.strip():
                        # Only log if it looks like it might be a header area
                        if total_rows < 100 or len(dates) > 0:
                            log(
                                f"Row {total_rows} Col {idx} Text: '{txt}' Dates: {dates}"
                            )
                    if dates:
                        row_date_map[idx] = dates
                        found_dates.extend(dates)

                # 2. Context Switch Strategy
                # If we detect a row with multiple dates, it's a Header Row.
                if len(found_dates) > 3:
                    current_date_map = row_date_map
                    headers_found += 1
                    # Extract month from first date for logging context
                    first_date = sorted(found_dates)[0]
                    current_month_context = first_date[:7]  # YYYY-MM
                    continue  # Valid header, move to next row (data usually follows)

                # 3. Data Extraction Strategy
                # If valid room name at index 0 and we have a date map...
                if not row:
                    continue

                raw_name = row[0]["text"].strip()
                # Heuristic: Room names are usually longer text, not just numbers
                if len(raw_name) > 3 and current_date_map:
                    room_key = normalize_room_name(raw_name)

                    # Iterate through known columns in date_map
                    for col_idx, date_list in current_date_map.items():
                        # Safety: ensure row has this column
                        if col_idx < len(row):
                            status = parse_status(row[col_idx])
                            # Apply validation status to ALL dates in this column (if merged)
                            for date_str in date_list:
                                data_map[(room_key, date_str)] = status
                        else:
                            # Missing column in data row?
                            # If the PDF structure is tabular, this shouldn't happen often
                            # unless the row is truncated.
                            pass

    log(
        f"Processed {total_rows} rows. Found {headers_found} headers. Total Data Points: {len(data_map)}"
    )
    return data_map


def audit_completeness(data_map, label):
    month_counts = defaultdict(set)
    for (room, date), status in data_map.items():
        month = date[:7]
        month_counts[month].add(date)

    log(f"--- AUDIT {label} ---")
    for m in sorted(month_counts.keys()):
        days = len(month_counts[m])
        log(f"  {m}: {days} days found.")


def generate_diff(map_old, map_new):
    diffs = []

    all_keys = set(map_old.keys()) | set(map_new.keys())
    sorted_keys = sorted(
        list(all_keys), key=lambda x: (x[1], x[0])
    )  # Sort by Date, then Room

    for key in sorted_keys:
        room, date = key
        val_old = map_old.get(key, "(None)")
        val_new = map_new.get(key, "(None)")

        if val_old != val_new:
            diffs.append({"date": date, "room": room, "old": val_old, "new": val_new})
    return diffs


def write_report(diffs, f_old, f_new):
    report_path = "final_comparison_report_v2.txt"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("--- COMPARISON REPORT (JSON STRATEGY) ---\n")
        f.write(f"Generated: {datetime.now()}\n")
        f.write(f"Old File: {os.path.basename(f_old)}\n")
        f.write(f"New File: {os.path.basename(f_new)}\n")
        f.write("-" * 50 + "\n\n")

        if not diffs:
            f.write("NO DIFFERENCES FOUND.\n")
        else:
            f.write(f"FOUND {len(diffs)} DIFFERENCES:\n\n")
            # Group by Room for readability
            diffs_by_room = defaultdict(list)
            for d in diffs:
                diffs_by_room[d["room"]].append(d)

            for room in sorted(diffs_by_room.keys()):
                f.write(f"ROOM: {room}\n")
                for item in diffs_by_room[room]:
                    f.write(f"  [{item['date']}] {item['old']} -> {item['new']}\n")
                f.write("\n")

    log(f"Report written to {report_path}")


def load_from_dump(filepath):
    """
    Parses a file that might be valid JSON or a Python string representation.
    """
    import json

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Try standard JSON
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        pass

    # 2. Fallback: Python literal eval (old format)
    # Try to find the start of the list
    if "pages_data =" in content:
        _, data_str = content.split("pages_data =", 1)
        data_str = data_str.strip()
    else:
        # Fallback: find first '['
        idx = content.find("[")
        if idx != -1:
            data_str = content[idx:]
        else:
            raise ValueError(f"Could not find list data in {filepath}")

    return ast.literal_eval(data_str)


def compare_json_extraction(f_old, f_new):
    log("--- JSON-BASED COMPARISON START ---")

    # 1. Extract Old
    log(f"Loading OLD: {os.path.basename(f_old)}")
    if f_old.endswith(".json") or f_old.endswith(".txt"):
        try:
            raw_old = load_from_dump(f_old)
        except Exception as e:
            log(f"Failed to load dump {f_old}: {e}. Trying extraction...")
            raw_old = extract_structured_data(f_old, quiet=True)
    else:
        raw_old = extract_structured_data(f_old, quiet=True)

    map_old = process_raw_data_to_map(raw_old)

    # 2. Extract New
    log(f"Loading NEW: {os.path.basename(f_new)}")
    if f_new.endswith(".json") or f_new.endswith(".txt"):
        try:
            raw_new = load_from_dump(f_new)
        except Exception as e:
            log(f"Failed to load dump {f_new}: {e}. Trying extraction...")
            raw_new = extract_structured_data(f_new, quiet=True)
    else:
        raw_new = extract_structured_data(f_new, quiet=True)

    map_new = process_raw_data_to_map(raw_new)

    # 3. Audit Completeness (Quick Check)
    audit_completeness(map_old, "OLD")
    audit_completeness(map_new, "NEW")

    # 4. Diff
    diffs = generate_diff(map_old, map_new)

    # 5. Report
    write_report(diffs, f_old, f_new)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python json_based_comparison.py <old_file> <new_file>")
        sys.exit(1)

    f_old = sys.argv[1]
    f_new = sys.argv[2]

    if not os.path.exists(f_old):
        print(f"Error: File not found: {f_old}")
        sys.exit(1)
    if not os.path.exists(f_new):
        print(f"Error: File not found: {f_new}")
        sys.exit(1)

    compare_json_extraction(f_old, f_new)

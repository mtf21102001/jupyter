import os
import sys
from datetime import datetime
from collections import defaultdict
from normalized_data_extractor import (
    extract_and_group_by_month,
    build_master_template,
    validate_and_normalize,
    parse_date,
)

# Reuse logging
LOG_FILE = "final_comparison_report.txt"


def log(msg, new_line=True):
    print(msg)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(msg + ("\n" if new_line else ""))


def convert_normalized_to_map(normalized_data):
    """
    Converts Normalized Rows into a flat Map for easy comparison.
    Key: (RoomName, DateString)
    Value: {text, color}
    """
    flat_map = {}

    for month_key, rows in normalized_data.items():
        for row in rows:
            room_name = row["room"]
            raw_cells = row["data"]
            date_map = row["date_map"]  # {col_idx: date_str}

            # Iterate cells and extract status based on date_map
            for col_idx, cell in enumerate(raw_cells):
                # Is this column a valid date?
                if col_idx not in date_map:
                    continue

                date_str = date_map[col_idx]
                text = cell["text"].strip()
                color = cell["bg_color"]

                # CLEAN TEXT: If text looks like a date, it's a Header artifact (Hybrid Row)
                # In the hybrid row, the cell text IS the date "01-Jan". We must ignore it.
                if parse_date(text) or text == "" or text == date_str:
                    # It's likely just a date label or empty.
                    # But sometimes status is empty.
                    # If it matches the date string, it's definitely noise.
                    if parse_date(text):
                        text = ""

                key = (room_name, date_str)
                flat_map[key] = {"text": text, "color": color}

    return flat_map


def audit_data_completeness(flat_map, label):
    """
    Prints a summary of found dates per month to verify if end-of-month dates are missing.
    """
    log(f"\n[AUDIT] Checking Data Completeness for: {label}")
    month_days = defaultdict(set)

    for room, date in flat_map.keys():
        month = date[:7]  # YYYY-MM
        month_days[month].add(date)

    for m in sorted(month_days.keys()):
        days = sorted(list(month_days[m]))
        if not days:
            continue

        start, end = days[0], days[-1]
        count = len(days)

        # Check for gaps/missing end of month
        # Simple heuristic: if count < 28, something is wrong.
        status_msg = ""
        if count < 28:
            status_msg = " [WARNING: LOW COUNT]"

        log(f"  {m}: Found {count} days. Range: {start} -> {end}{status_msg}")


def compare_files(f_old, f_new):
    log(f"--- COMPARISON REPORT ---")
    log(f"Generated: {datetime.now()}")
    log(f"OLD: {os.path.basename(f_old)}")
    log(f"NEW: {os.path.basename(f_new)}")
    log("-" * 50)

    # 1. EXTRACT & NORMALIZE OLD
    log(f"\n[Processing OLD File]...")
    groups_old = extract_and_group_by_month(f_old)
    # We build the template from OLD file usually (or both?)
    # Let's build from OLD as reference.
    template, std_len = build_master_template(groups_old)
    log(f"  Master Template: {std_len} rooms.")
    data_old = validate_and_normalize(groups_old, template, std_len)

    # 2. EXTRACT & NORMALIZE NEW
    log(f"\n[Processing NEW File]...")
    groups_new = extract_and_group_by_month(f_new)
    # We MUST use the SAME template for NEW file to ensure alignment!
    # Normalize NEW using OLD template.
    data_new = validate_and_normalize(groups_new, template, std_len)

    # 3. CONVERT TO MAPS
    map_old = convert_normalized_to_map(data_old)
    map_new = convert_normalized_to_map(data_new)

    # 4. AUDIT
    audit_data_completeness(map_old, "OLD FILE")
    audit_data_completeness(map_new, "NEW FILE")

    log(f"\n[Comparison Stats]")
    log(f"  Old Data Points: {len(map_old)}")
    log(f"  New Data Points: {len(map_new)}")

    # 5. DIFF
    all_keys = sorted(
        list(set(map_old.keys()) | set(map_new.keys())), key=lambda k: (k[1], k[0])
    )

    changes = []
    for key in all_keys:
        room, date = key
        val_old = map_old.get(key)
        val_new = map_new.get(key)

        c_old = (val_old["color"] or "None") if val_old else "MISSING"
        c_new = (val_new["color"] or "None") if val_new else "MISSING"

        t_old = (val_old["text"] or "") if val_old else ""
        t_new = (val_new["text"] or "") if val_new else ""

        if c_old != c_new or t_old != t_new:
            # Ignore double missing
            if c_old == "MISSING" and c_new == "MISSING":
                continue

            # Identify Status (Open/Close)
            # Simple heuristic for report readability
            status_summary = "CHANGED"
            if "CLOSE" in t_new.upper() or c_new != "None":
                status_summary = "CLOSED"
            if "OPEN" in t_new.upper() or (t_new == "" and c_new == "None"):
                status_summary = "OPENED"

            changes.append(
                {
                    "room": room,
                    "date": date,
                    "old": f"{t_old} ({c_old})",
                    "new": f"{t_new} ({c_new})",
                    "type": status_summary,
                }
            )

    log(f"\n--- DIFFERENCES FOUND: {len(changes)} ---")
    for delta in changes:
        log(f"[{delta['date']}] {delta['room']}")
        log(f"   OLD: {delta['old']}")
        log(f"   NEW: {delta['new']}")
        log("-" * 30)


if __name__ == "__main__":
    # Clear log
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write("")

    base_dir = r"D:\Z-programs\jupyter\pdf_to_html_test\uploads"
    f_old = os.path.join(
        base_dir, "Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 290126.pdf"
    )
    f_new = os.path.join(
        base_dir, "Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 050226.pdf"
    )

    compare_files(f_old, f_new)

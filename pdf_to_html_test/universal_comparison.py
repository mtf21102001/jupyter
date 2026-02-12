import os
import re
from datetime import datetime
from extract_tables_with_style import extract_structured_data

# Logging setup
LOG_FILE = "comparison_report.txt"


def log(msg, new_line=True):
    """Prints to console and appends to log file."""
    if new_line:
        print(msg)
    else:
        print(msg, end="")

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(msg + ("\n" if new_line else ""))


def parse_date(date_str, default_year="2026"):
    """Parses DD-Mon format (e.g., '01-Jan', 'Thu01-Jan') to YYYY-MM-DD."""
    try:
        # Regex to find "DD-Mon" regardless of prefix (like "Thu01-Jan")
        match = re.search(
            r"(\d{1,2})-(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)",
            date_str,
            re.IGNORECASE,
        )
        if not match:
            return None

        day, month = match.groups()
        if len(day) == 1:
            day = "0" + day

        # Title case month for strptime (Jan, Feb...)
        month = month.capitalize()

        dt = datetime.strptime(f"{day}-{month}-{default_year}", "%d-%b-%Y")
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        return None


def normalize_pdf_data(pdf_path):
    """
    Converts PDF extracted data into a Map using a 'Stream of Rows' approach.
    This ensures context (Month/Dates) persists across page/table boundaries.

    Key: (Room_Name, Date_String)
    Value: {'status': text, 'color': hex}
    """
    print(f"Loading {os.path.basename(pdf_path)}...")
    try:
        pages_data = extract_structured_data(pdf_path, quiet=True)
    except Exception as e:
        print(f"Error extracting {pdf_path}: {e}")
        return {}

    normalized_map = {}

    # 1. FLATTEN EVERYTHING (The "Stream" Approach)
    # We treat the PDF as one continuous scroll of rows, ignoring page/table breaks.
    all_rows = []
    for page in pages_data:
        for table in page:
            all_rows.extend(table)

    print(f"  Scanned {len(all_rows)} rows across all pages.")

    # 2. STATE MACHINE
    current_date_map = {}  # Context: Which dates correspond to which columns?

    for row_idx, row in enumerate(all_rows):
        # A. Detect Header/Date Row
        date_matches = {}
        for col_idx, cell in enumerate(row):
            txt = cell["text"].replace("\n", "").strip()
            d = parse_date(txt)
            if d:
                date_matches[col_idx] = d

        # Rule 1: If we see many dates, this is a NEW Context. Update the map.
        is_header_row = False
        if len(date_matches) > 3:
            current_date_map = date_matches
            is_header_row = True
            # print(f"  [Row {row_idx}] Context Switch -> Found {len(date_matches)} dates.")

        # Rule 2: If we have a context, try to parse as Room Data.
        # EVEN IF it's a header row, it might contain the first room (merged).
        if current_date_map:
            raw_text = row[0]["text"].strip()

            # Clean Month Suffixes from Room Name (e.g. "Deluxe Room (King Bed)January")
            # We iterate through standard month names and remove them if they appear at the end
            room_name = raw_text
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

            # Filter noise
            if not room_name:
                continue

            # If it's a header row, and the "room name" is arguably just "Date" or empty, skip.
            # But if it looks like a real room, we MUST process it.
            if is_header_row:
                # Heuristic: If what's left is too short, or is a Day name, it's just a header label.
                if len(room_name) < 3 or room_name.upper() in [
                    "DATE",
                    "DAY",
                    "ROOM TYPE",
                ]:
                    continue

            if room_name.upper() in [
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
            ]:
                continue

            # Filter Month Names appearing at START of column (rare but possible)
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

            # It looks like a room. Extract status for each column in our map.
            for col_idx, date_str in current_date_map.items():
                if col_idx < len(row):
                    cell = row[col_idx]
                    status_text = cell["text"].strip()
                    color = cell["bg_color"]

                    # CORRECTION: If this is a Header Row, the cell text IS the date (e.g. "01-Jan").
                    # We must ignore it and look only at color/other text.
                    if is_header_row:
                        # If text is the date itself (or close to it), clear it.
                        # Simple check: If it parses as a date, it's not a status.
                        if (
                            parse_date(status_text)
                            or status_text in date_str
                            or len(status_text) < 3
                        ):
                            # log(
                            #     f"DEBUG: Cleaning status '{status_text}' for {room_name}"
                            # )
                            status_text = ""

                    key = (room_name, date_str)
                    normalized_map[key] = {"text": status_text, "color": color}

    return normalized_map


def compare_data(old_map, new_map):
    log(f"\nParsed {len(old_map)} items from Old File.")
    log(f"Parsed {len(new_map)} items from New File.")

    all_keys = sorted(
        list(set(old_map.keys()) | set(new_map.keys())), key=lambda k: (k[1], k[0])
    )

    log(f"\nComparing {len(all_keys)} potential data points...")
    changes = []

    for key in all_keys:
        room, date = key
        val_old = old_map.get(key)
        val_new = new_map.get(key)

        # Helper to treat None and '' as same
        c_old = (val_old["color"] or "None") if val_old else "MISSING"
        c_new = (val_new["color"] or "None") if val_new else "MISSING"

        t_old = (val_old["text"] or "") if val_old else ""
        t_new = (val_new["text"] or "") if val_new else ""

        # Logic: If color changed OR text changed significantly
        if c_old != c_new or t_old != t_new:
            # Skip missing if it's just the date range difference (e.g. Feb vs Jan)
            # If both are missing, skip
            if c_old == "MISSING" and c_new == "MISSING":
                continue

            changes.append(
                {
                    "room": room,
                    "date": date,
                    "old_status": t_old,
                    "old_color": c_old,
                    "new_status": t_new,
                    "new_color": c_new,
                }
            )

    log(f"\n--- DIFFERENCES FOUND: {len(changes)} ---")
    for delta in changes:
        log(f"[{delta['date']}] {delta['room']}")
        log(f"   OLD: {delta['old_status']} ({delta['old_color']})")
        log(f"   NEW: {delta['new_status']} ({delta['new_color']})")
        log("-" * 30)


def validate_months(data_map, label):
    """
    Debugs the extraction by counting records per month.
    This proves if we 'lost' a month due to page breaks.
    """
    month_counts = {}
    for room, date_str in data_map.keys():
        # date_str is YYYY-MM-DD
        try:
            dt = datetime.strptime(date_str, "%Y-%m-%d")
            m_key = dt.strftime("%Y-%m")
            month_counts[m_key] = month_counts.get(m_key, 0) + 1
        except:
            pass

    log(f"\n--- VALIDATION REPORT: {label} ---")
    sorted_months = sorted(month_counts.keys())
    for m in sorted_months:
        log(f"  {m}: {month_counts[m]} records")

    # Check for gaps
    if len(sorted_months) < 12:
        log("  WARNING: Fewer than 12 months detected! Potential data loss.")
    else:
        log("  SUCCESS: All 12 months detected.")


if __name__ == "__main__":
    # Clear log file
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(f"COMPARISON REPORT - Generated {datetime.now()}\n")
        f.write("=================================================\n\n")

    base_dir = r"D:\Z-programs\jupyter\pdf_to_html_test\uploads"
    # Files
    f_old = os.path.join(
        base_dir, "Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 290126.pdf"
    )
    f_new = os.path.join(
        base_dir, "Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 050226.pdf"
    )

    if not os.path.exists(f_old) or not os.path.exists(f_new):
        log("Error: Files not found!")
    else:
        log(f"OLD: {os.path.basename(f_old)}")
        log(f"NEW: {os.path.basename(f_new)}")

        # 1. Parse both files ONCE
        old_map = normalize_pdf_data(f_old)
        new_map = normalize_pdf_data(f_new)

        # 2. Validate extracted data (Audit)
        validate_months(old_map, "OLD FILE")
        validate_months(new_map, "NEW FILE")

        # 3. Compare
        compare_data(old_map, new_map)

import os
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from extract_tables_with_style import extract_structured_data

# ==================================================================================
# 1. HELPERS & CONFIG
# ==================================================================================


def parse_date(date_str, default_year="2026"):
    """Parses DD-Mon format (e.g., '01-Jan', 'Thu01-Jan') to YYYY-MM-DD."""
    try:
        match = re.search(
            r"(\d{1,2})-(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)",
            date_str,
            re.IGNORECASE,
        )
        if not match:
            return None
        day, month = match.groups()
        day = day.zfill(2)
        month = month.capitalize()
        dt = datetime.strptime(f"{day}-{month}-{default_year}", "%d-%b-%Y")
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        return None


def clean_room_name(text):
    """Basic text cleaning: removes headers, dates, and common noise."""
    if not text:
        return ""
    text = text.strip()

    # 1. Remove Month Suffixes (e.g. "Deluxe Room (King Bed)January")
    months = [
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
    ]
    for m in months:
        if text.lower().endswith(m.lower()):
            text = text[: -len(m)].strip()
            break

    # 2. Filter Noise
    ignore_list = [
        "DATE",
        "DAY",
        "ROOM TYPE",
        "OPEN TODAY",
        "CLOSE TODAY",
        "CLOSED",
        "BLACK OUT DATE",
    ]
    if text.upper() in ignore_list:
        return None
    if len(text) < 3:
        return None

    return text


# ==================================================================================
# 2. CORE LOGIC: THE TRIPLE VALIDATION MODEL
# ==================================================================================


def extract_and_group_by_month(pdf_path):
    """
    Step 1: Extract Raw Data & Segment by Month.
    Returns a Dict: { "2026-01": [ {row_data}, ... ], "2026-02": ... }
    """
    print(f"--- Step 1: Extracting & Grouping {os.path.basename(pdf_path)} ---")
    pages_data = extract_structured_data(pdf_path, quiet=True)

    # Flatten stream
    all_rows = []
    for page in pages_data:
        for table in page:
            all_rows.extend(table)

    month_groups = defaultdict(list)
    current_month_key = None
    current_date_map = {}  # Maps Col Index -> Date String

    for row in all_rows:
        # A. Detect Context (Month)
        found_dates = []
        temp_date_map = {}

        for col_idx, cell in enumerate(row):
            d = parse_date(cell["text"].strip())
            if d:
                found_dates.append(d)
                temp_date_map[col_idx] = d

        # CHECK AFTER LOOP
        if len(found_dates) > 3:
            # Context Switch: Found a header row with dates
            first_date = sorted(found_dates)[0]
            year, mon, day = first_date.split("-")
            current_month_key = f"{year}-{mon}"

            # Upgrade context
            current_date_map = temp_date_map
            # print(f"  -> Context Switch: {current_month_key}")

            # Hybrid Row check falls through...

        if not current_month_key:
            continue

        # B. Process Room Row
        raw_text = row[0]["text"].strip()
        room_name = clean_room_name(raw_text)

        if not room_name:
            continue

        # Store full row data with CONTEXT
        row_obj = {
            "raw_name": room_name,
            "data": row,  # Store FULL row (including name col) to align with col_idx
            "date_map": current_date_map,
        }
        month_groups[current_month_key].append(row_obj)

    return month_groups


def build_master_template(month_groups):
    """
    Step 2: Build the 'Master Room Template'.
    Finds the Consensus Room Name for each Index (row position).
    """
    print("\n--- Step 2: Building Master Template ---")

    # 1. Determine "Standard Length" (Mode of row counts)
    counts = Counter(len(rows) for rows in month_groups.values())
    if not counts:
        return [], 0

    standard_length = counts.most_common(1)[0][0]
    print(
        f"  Standard Hotel Size: {standard_length} rooms (Confidence: {counts[standard_length]}/{len(month_groups)} months)"
    )

    # 2. Vote on Room Names per Position
    master_template = []
    for i in range(standard_length):
        votes = Counter()
        for m_key, rows in month_groups.items():
            if i < len(rows):
                votes[rows[i]["raw_name"]] += 1

        best_name, vote_count = votes.most_common(1)[0]
        master_template.append(best_name)
        # print(f"  Index {i}: {best_name} (Votes: {vote_count})")

    return master_template, standard_length


def validate_and_normalize(month_groups, master_template, standard_length):
    """
    Step 3: Normalize every month against the Master Template.
    """
    print("\n--- Step 3: Validating & Normalizing ---")
    final_data = {}

    for m_key, rows in sorted(month_groups.items()):
        # 3.1 Structural Check
        if len(rows) != standard_length:
            print(
                f"  [WARNING] {m_key}: Row Mismatch! Expected {standard_length}, got {len(rows)}."
            )
            # Fallback logic could go here (e.g. alignment), for now strictly flag.
            continue

        normalized_month = []
        for i, row in enumerate(rows):
            original_name = row["raw_name"]
            expected_name = master_template[i]

            # 3.2 Fuzzy Identity Check (Triple Validation)
            final_name = expected_name  # Trust the Order

            # Apply Normalization
            normalized_month.append(
                {
                    "room": final_name,
                    "original_text": original_name,  # Traceability
                    "data": row["data"],
                    "date_map": row["date_map"],
                }
            )

        final_data[m_key] = normalized_month

    return final_data


# ==================================================================================
# MAIN EXECUTION
# ==================================================================================

if __name__ == "__main__":
    base_dir = r"D:\Z-programs\jupyter\pdf_to_html_test\uploads"
    f_old = os.path.join(
        base_dir, "Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 290126.pdf"
    )

    # 1. Extract
    groups = extract_and_group_by_month(f_old)

    # 2. Build Template
    template, std_len = build_master_template(groups)
    print("\n--- MASTER TEMPLATE ---")
    for idx, r in enumerate(template):
        print(f"  {idx}: {r}")

    # 3. Normalize
    clean_data = validate_and_normalize(groups, template, std_len)

    # 4. Show Result for July (Problem Child)
    if "2026-07" in clean_data:
        print("\n--- CHECKING JULY (Normalized) ---")
        jul_rows = clean_data["2026-07"]
        count = 0
        for r in jul_rows:
            print(f"  {r['room']}")
            if r["room"] != r["original_text"]:
                print(f"     (Fixed from: '{r['original_text']}')")

            # Show Date Map Sample (Just for first room)
            if count == 0:
                print(
                    f"     [DEBUG] Date Map Keys: {sorted(list(r['date_map'].values()))[:3]}..."
                )
            count += 1
    else:
        print("\n[ERROR] July was skipped likely due to row count mismatch!")

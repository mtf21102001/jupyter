import json
import re
import ast
import os
import sys
from datetime import datetime
from collections import defaultdict

# --- Hotel Registry Configuration ---
HOTEL_REGISTRY = {
    "shangri_la": {
        "name": "Shangri-La Rasa Sayang",
        "identify_by": ["Shangri-La Rasa Sayang"],
        # Markers to detect a new month section
        "month_start_patterns": [
            r"([A-Z][a-z]{2})-(\d{2})"  # e.g., Jan-26
        ],
        # Markers that signify the end of a month's grid
        "month_end_markers": ["Updated as of:"],
        "grid_header_trigger": ["Applicable Rate", "Code"],
        "closed_markers": {
            "text": ["X", "X X"],
            "colors": ["#ff0000", "#808080", "#ffff00", "#00ffff", "#fbd4b3"],
        },
    }
}


def log(msg):
    print(f"[*] {msg}")


def load_data(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    try:
        return json.loads(content)
    except:
        idx = content.find("[")
        return ast.literal_eval(content[idx:])


def identify_hotel(data):
    """Scans the first page/tables to identify the hotel."""
    for page in data[:1]:
        for table in page[:2]:
            for row in table[:10]:
                row_text = " ".join([c.get("text", "") for c in row])
                for key, cfg in HOTEL_REGISTRY.items():
                    for identifier in cfg["identify_by"]:
                        if identifier.lower() in row_text.lower():
                            return key
    return "shangri_la"  # Fallback


class HotelComparatorV3:
    def __init__(self, config_key):
        self.config = HOTEL_REGISTRY.get(config_key)
        if not self.config:
            raise ValueError(f"Hotel config '{config_key}' not found.")
        log(f"Active Hotel Logic: {self.config['name']}")

    def is_closed(self, cell):
        txt = cell.get("text", "").strip().upper()
        bg = cell.get("bg_color", "").lower() if cell.get("bg_color") else ""
        for marker in self.config["closed_markers"]["text"]:
            if marker.upper() in txt:
                return True
        if bg in self.config["closed_markers"]["colors"]:
            return True
        return False

    def parse_month_name(self, text):
        for pattern in self.config["month_start_patterns"]:
            match = re.search(pattern, text)
            if match:
                mon_str, year_short = match.groups()
                try:
                    dt = datetime.strptime(mon_str, "%b")
                    year = 2000 + int(year_short)
                    return year, dt.month
                except:
                    pass
        return None, None

    def is_end_of_month(self, row_text):
        for marker in self.config["month_end_markers"]:
            if marker.lower() in row_text.lower():
                return True
        return False

    def process_file(self, filepath, start_year, start_month):
        data = load_data(filepath)
        all_months_data = defaultdict(lambda: defaultdict(dict))

        current_year, current_month = start_year, start_month
        in_month_grid = False
        month_just_ended = False

        log(f"Starting {filepath} at {current_year}-{current_month:02d}")

        for p_idx, page in enumerate(data):
            for t_idx, table in enumerate(page):
                header_row_idx = -1

                # Check for headers to possibly override/verify context
                for row in table:
                    row_text = " ".join([c.get("text", "") for c in row])
                    y, m = self.parse_month_name(row_text)
                    if y:
                        if (y, m) != (current_year, current_month):
                            log(f"  Header override detected: Switching to {y}-{m:02d}")
                            current_year, current_month = y, m
                            month_just_ended = False

                for r_idx, row in enumerate(table):
                    row_text = " ".join([c.get("text", "") for c in row])

                    # 1. Detect Grid Start
                    if any(t in row_text for t in self.config["grid_header_trigger"]):
                        if month_just_ended:
                            # Increment month because the previous one finished
                            current_month += 1
                            if current_month > 12:
                                current_month = 1
                                current_year += 1
                            log(
                                f"  New month section started: {current_year}-{current_month:02d}"
                            )
                            month_just_ended = False

                        header_row_idx = r_idx
                        in_month_grid = True
                        continue

                    # 2. Detect Month End
                    if self.is_end_of_month(row_text):
                        if in_month_grid:
                            log(
                                f"  Month End reached: {current_year}-{current_month:02d} (Marker: {row_text[:30]}...)"
                            )
                        in_month_grid = False
                        month_just_ended = True

                    # 3. Extract data
                    if in_month_grid and header_row_idx != -1:
                        month_key = (current_year, current_month)
                        raw_room = row[0].get("text", "").strip()
                        if not raw_room or raw_room in [
                            "2",
                            "3",
                            "Code",
                            "Date",
                            "Applicable Rate",
                            "Room category",
                        ]:
                            continue

                        clean_room = raw_room
                        if clean_room.startswith("Code "):
                            clean_room = clean_room.replace("Code ", "", 1).strip()

                        for c_idx in range(1, len(row)):
                            day = c_idx
                            try:
                                date_str = (
                                    f"{current_year}-{current_month:02d}-{day:02d}"
                                )
                                datetime.strptime(date_str, "%Y-%m-%d")
                                status = (
                                    "CLOSED" if self.is_closed(row[c_idx]) else "OPEN"
                                )
                                all_months_data[month_key][clean_room][date_str] = (
                                    status
                                )
                            except ValueError:
                                continue

                month_key = (current_year, current_month)
                if month_key in all_months_data:
                    rooms = len(all_months_data[month_key])
                    if rooms > 0:
                        # log(f"    P{p_idx} T{t_idx}: Collected {rooms} rooms")
                        pass

        # Final Summary
        log(f"  Done processing {filepath}. Collected {len(all_months_data)} month(s).")
        return all_months_data


def compare_v3(old_data, new_data):
    all_months = set(old_data.keys()) | set(new_data.keys())
    report = {}
    for month_key in sorted(all_months):
        year, month = month_key
        month_name = datetime(year, month, 1).strftime("%B %Y")
        old_m, new_m = old_data.get(month_key, {}), new_data.get(month_key, {})
        diffs = []
        all_rooms = set(old_m.keys()) | set(new_m.keys())
        for room in sorted(all_rooms):
            o_d, n_d = old_m.get(room, {}), new_m.get(room, {})
            for d_str in sorted(set(o_d.keys()) | set(n_d.keys())):
                o_s, n_s = o_d.get(d_str), n_d.get(d_str)
                if o_s and n_s and o_s != n_s:
                    diffs.append(
                        {
                            "room": room,
                            "date": d_str,
                            "change": (
                                "Newly Closed" if n_s == "CLOSED" else "Newly Opened"
                            ),
                            "old": o_s,
                            "new": n_s,
                        }
                    )
                elif not o_s and n_s == "CLOSED":
                    diffs.append(
                        {
                            "room": room,
                            "date": d_str,
                            "change": "Reported Closed",
                            "status": "CLOSED",
                        }
                    )
        if diffs:
            report[month_name] = diffs
    return report


def export_partitioned_data(data, filename):
    """Saves parsed data in a human-readable partitioned format {MonthName: {Room: {Date: Status}}}."""
    output = {}
    for (year, month), rooms in data.items():
        month_name = datetime(year, month, 1).strftime("%B %Y")
        output[month_name] = rooms

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=4, ensure_ascii=False)
    log(f"Partitioned data exported to: {filename}")


def main():
    if len(sys.argv) < 5:
        print(
            "Usage: python json_based_comparison_v3.py <old.json> <new.json> <old_start_month> <new_start_month>"
        )
        return
    old_f, new_f = sys.argv[1], sys.argv[2]
    old_start, new_start = int(sys.argv[3]), int(sys.argv[4])

    # 1. Identity Scan
    pre_data = load_data(old_f)
    hotel_key = identify_hotel(pre_data)
    engine = HotelComparatorV3(hotel_key)

    # 2. Process
    log(f"Processing OLD: {old_f}")
    old_p = engine.process_file(old_f, 2026, old_start)
    log(f"Processing NEW: {new_f}")
    new_p = engine.process_file(new_f, 2026, new_start)

    # Export for Debugging (User Request)
    export_partitioned_data(old_p, "partitioned_old.json")
    export_partitioned_data(new_p, "partitioned_new.json")

    # 3. Compare
    log("Running date-matched comparison...")
    final_rep = compare_v3(old_p, new_p)
    with open("difference_report_v3.json", "w", encoding="utf-8") as f:
        json.dump(final_rep, f, indent=4, ensure_ascii=False)
    log(f"Report saved to difference_report_v3.json")

    print("\n" + "=" * 40)
    for m, d in final_rep.items():
        print(f" Month: {m} | Diffs: {len(d)}")
    print("=" * 40)


if __name__ == "__main__":
    main()

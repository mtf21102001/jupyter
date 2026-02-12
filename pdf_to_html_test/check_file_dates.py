import json
import re
import ast
from datetime import datetime
from collections import defaultdict

DATE_FOOTER_PATTERNS = [r"Updated as of:", r"as of email date", r"as of:"]


def load_from_dump(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    try:
        return json.loads(content)
    except:
        idx = content.find("[")
        return ast.literal_eval(content[idx:])


def extract_date_from_row(row):
    row_text = " ".join([c.get("text", "") for c in row])
    for cell in row:
        txt = cell.get("text", "").strip()
        match = re.search(r"(\d{1,2})-([A-Za-z]{3})-(\d{2,4})", txt)
        if match:
            day, mon_str, year_str = match.groups()
            try:
                y = int(year_str)
                if y < 100:
                    y += 2000
                dt = datetime.strptime(f"{mon_str}", "%b")
                return y, dt.month
            except:
                pass
    return None, None


def check_dates(filepath):
    data = load_from_dump(filepath)
    dates_found = set()
    current_year, current_month = 2026, 2

    for page in data:
        for table in page:
            header_row_idx = -1
            for r_idx, row in enumerate(table):
                y, m = extract_date_from_row(row)
                if y:
                    current_year, current_month = y, m
                row_text = " ".join([c.get("text", "") for c in row])
                if "Applicable Rate" in row_text or "Code" in row_text:
                    header_row_idx = r_idx

            if header_row_idx != -1:
                for r_idx in range(header_row_idx + 1, len(table)):
                    row = table[r_idx]
                    for c_idx in range(1, len(row)):
                        try:
                            date_str = f"{current_year}-{current_month:02d}-{c_idx:02d}"
                            datetime.strptime(date_str, "%Y-%m-%d")
                            dates_found.add(date_str)
                        except:
                            pass

    print(
        f"Dates in {filepath}: {sorted(list(dates_found))[:5]} ... {sorted(list(dates_found))[-5:]} (Total unique dates: {len(dates_found)})"
    )


if __name__ == "__main__":
    check_dates("raw_data_dump8.json")
    check_dates("raw_data_dump7.json")

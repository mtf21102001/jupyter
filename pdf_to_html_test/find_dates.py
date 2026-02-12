import json
import re

months = [
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
]
pattern = "|".join(months)


def find_dates(filename):
    with open(filename, "r", encoding="utf-8") as f:
        data = json.load(f)

    found = False
    for p_idx, page in enumerate(data):
        for t_idx, table in enumerate(page):
            for r_idx, row in enumerate(table):
                for c_idx, cell in enumerate(row):
                    txt = cell.get("text", "").strip()
                    if re.search(pattern, txt, re.IGNORECASE):
                        print(f"FOUND at P{p_idx} T{t_idx} R{r_idx} C{c_idx}: '{txt}'")
                        found = True
                        # Don't return, find all occurrences in first few tables
    if not found:
        print("No months found in text fields.")


if __name__ == "__main__":
    find_dates("raw_data_dump7.json")

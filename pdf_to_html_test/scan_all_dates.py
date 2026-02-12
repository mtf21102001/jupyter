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
pattern = r"(\d{1,2})-([A-Za-z]{3})-(\d{2,4})"


def scan_all_dates(filename):
    with open(filename, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"Scanning {filename} for dates...")
    for p_idx, page in enumerate(data):
        for t_idx, table in enumerate(page):
            for r_idx, row in enumerate(table):
                for c_idx, cell in enumerate(row):
                    txt = cell.get("text", "").strip()
                    match = re.search(pattern, txt)
                    if match:
                        print(f"P{p_idx} T{t_idx} R{r_idx} C{c_idx}: {txt}")


if __name__ == "__main__":
    scan_all_dates("raw_data_dump7.json")

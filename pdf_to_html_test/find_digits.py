import json
import re


def find_digits(filename):
    with open(filename, "r", encoding="utf-8") as f:
        data = json.load(f)

    for p_idx, page in enumerate(data):
        for t_idx, table in enumerate(page):
            for r_idx, row in enumerate(table):
                for c_idx, cell in enumerate(row):
                    txt = cell.get("text", "").strip()
                    if re.match(r"^\d{1,2}$", txt):  # Pure digits like 1, 2, 3...
                        print(f"DIGIT at P{p_idx} T{t_idx} R{r_idx} C{c_idx}: '{txt}'")
                    elif re.search(r"\d", txt) and len(txt) < 10:
                        print(
                            f"NUMERIC at P{p_idx} T{t_idx} R{r_idx} C{c_idx}: '{txt}'"
                        )


if __name__ == "__main__":
    find_digits("raw_data_dump7.json")

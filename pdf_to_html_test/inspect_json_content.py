import json
import sys


def inspect(filename):
    with open(filename, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"Loaded {filename}, type: {type(data)}, length: {len(data)}")

    count = 0
    headers_found = 0

    for page_idx, page in enumerate(data):
        for table_idx, table in enumerate(page):
            for row_idx, row in enumerate(table):
                row_text = []
                for cell in row:
                    txt = cell.get("text", "").strip()
                    if txt:
                        row_text.append(txt)

                if row_text:
                    print(f"P{page_idx} T{table_idx} R{row_idx}: {row_text}")
                    count += 1
                    if count > 50:
                        return


if __name__ == "__main__":
    inspect("raw_data_dump7.json")

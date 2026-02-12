import json

with open(
    r"d:\Z-programs\jupyter\pdf_to_html_test\raw_data_dump7.json", "r", encoding="utf-8"
) as f:
    data = json.load(f)

for p_idx, page in enumerate(data):
    if len(page) > 0:
        table = page[0]
        print(f"--- Page {p_idx} ---")
        count = 0
        for r_idx, row in enumerate(table):
            texts = [cell.get("text", "").strip() for cell in row]
            if any(texts):
                print(f"Row {r_idx:2}: {texts[:5]}...")
                count += 1
                if count >= 10:
                    break

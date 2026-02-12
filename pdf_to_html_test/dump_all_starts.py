import json

with open(
    r"d:\Z-programs\jupyter\pdf_to_html_test\raw_data_dump7.json", "r", encoding="utf-8"
) as f:
    data = json.load(f)

for p_idx, page in enumerate(data):
    for t_idx, table in enumerate(page):
        print(f"--- Page {p_idx} Table {t_idx} ---")
        for r_idx, row in enumerate(table[:20]):
            texts = [cell.get("text", "").strip() for cell in row]
            if any(texts):
                print(f"Row {r_idx:2}: {texts}")

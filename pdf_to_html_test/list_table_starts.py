import json

with open(
    r"d:\Z-programs\jupyter\pdf_to_html_test\raw_data_dump7.json", "r", encoding="utf-8"
) as f:
    data = json.load(f)

for p_idx, page in enumerate(data):
    for t_idx, table in enumerate(page):
        if len(table) > 0:
            texts = [cell.get("text", "").strip() for cell in table[0]]
            print(f"P{p_idx} T{t_idx} R0: {texts[:10]}...")

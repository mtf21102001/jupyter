import json

with open(
    r"d:\Z-programs\jupyter\pdf_to_html_test\raw_data_dump7.json", "r", encoding="utf-8"
) as f:
    data = json.load(f)

table = data[0][0]
for i, row in enumerate(table[:100]):
    row_text = []
    for cell in row:
        txt = cell.get("text", "").strip()
        if txt:
            row_text.append(txt)
    if row_text:
        print(f"Row {i:2}: {row_text}")

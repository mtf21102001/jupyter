import json

with open(
    r"d:\Z-programs\jupyter\pdf_to_html_test\raw_data_dump7.json", "r", encoding="utf-8"
) as f:
    data = json.load(f)

table = data[0][0]
for i in range(11):
    if i < len(table):
        row = table[i]
        texts = [cell.get("text", "").strip() for cell in row]
        print(f"Row {i:2}: {texts}")

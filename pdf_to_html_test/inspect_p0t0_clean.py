import json

with open(
    r"d:\Z-programs\jupyter\pdf_to_html_test\raw_data_dump7.json", "r", encoding="utf-8"
) as f:
    data = json.load(f)

table = data[0][0]
for i, row in enumerate(table[:100]):
    texts = [cell.get("text", "").strip() for cell in row]
    if any(texts):
        # Print the row if it has any content
        print(f"Row {i:2}: {' | '.join(texts)}")

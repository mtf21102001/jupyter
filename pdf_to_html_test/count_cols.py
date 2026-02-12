import json

with open(
    r"d:\Z-programs\jupyter\pdf_to_html_test\raw_data_dump7.json", "r", encoding="utf-8"
) as f:
    data = json.load(f)

for p_idx, page in enumerate(data):
    if len(page) > 0:
        table = page[0]
        # Find the first row that looks like data (e.g. Deluxe Garden View)
        for row in table:
            texts = [cell.get("text", "").strip() for cell in row]
            if "Deluxe Garden View" in texts[0]:
                print(f"Page {p_idx} - Columns: {len(row)}")
                break

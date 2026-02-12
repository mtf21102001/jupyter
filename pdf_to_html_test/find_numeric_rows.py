import json

with open(
    r"d:\Z-programs\jupyter\pdf_to_html_test\raw_data_dump7.json", "r", encoding="utf-8"
) as f:
    data = json.load(f)

for p_idx, page in enumerate(data):
    for t_idx, table in enumerate(page):
        for r_idx, row in enumerate(table):
            texts = [cell.get("text", "").strip() for cell in row]
            # Check if text contains "01", "02", "03" or "1", "2", "3"
            matches = [t for t in texts if t in ["01", "02", "03", "1", "2", "3"]]
            if len(set(matches)) >= 3:
                print(f"P{p_idx} T{t_idx} R{r_idx}: {texts}")

import json
from collections import Counter

with open(
    r"d:\Z-programs\jupyter\pdf_to_html_test\raw_data_dump7.json", "r", encoding="utf-8"
) as f:
    data = json.load(f)

texts = []
for page in data:
    for table in page:
        for row in table:
            row_text = " ".join([cell.get("text", "").strip() for cell in row]).strip()
            if row_text:
                texts.append(row_text)

counts = Counter(texts)
for text, count in counts.most_common():
    if count == 1 or count == 4:  # 4 might be the number of pages
        print(f"Count {count}: {text[:100]}")

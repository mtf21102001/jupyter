import json
from collections import Counter


def list_texts(filename):
    with open(filename, "r", encoding="utf-8") as f:
        data = json.load(f)

    texts = Counter()
    for page in data:
        for table in page:
            for row in table:
                for cell in row:
                    txt = cell.get("text", "").strip()
                    if txt:
                        texts[txt] += 1

    print(f"Top 100 texts in {filename}:")
    for t, c in texts.most_common(100):
        print(f"[{c}] {t}")


if __name__ == "__main__":
    list_texts("raw_data_dump7.json")

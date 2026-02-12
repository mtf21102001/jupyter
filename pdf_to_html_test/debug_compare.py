import json


def debug_json(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    print(f"\n--- DEBUG: {path} ---")
    table = data[0] if isinstance(data, list) and len(data) > 0 else data
    for i, row in enumerate(table[:20]):
        if not isinstance(row, list) or len(row) == 0:
            continue
        texts = [cell.get("text", "").strip() for cell in row]
        colors = [(cell.get("bg_color") or "").lower() for cell in row]
        if any(texts):
            print(
                f"Row {i:2}: {texts[0]} | Colors: {colors[1:5]}... | Statuses: {texts[1:5]}..."
            )


debug_json(
    r"D:\Z-programs\jupyter\pdf_to_html_test\Rasa Sayang\Snapshots\Snapshot_20260212_170054_raw_data_dump7\MonthlyReports\01-February-2026.json"
)
debug_json(
    r"D:\Z-programs\jupyter\pdf_to_html_test\Rasa Sayang\Snapshots\Snapshot_20260212_170126_raw_data_dump8\MonthlyReports\01-February-2026.json"
)

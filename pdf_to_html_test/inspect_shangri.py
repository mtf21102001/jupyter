import os
import glob
from extract_tables_with_style import extract_structured_data

UPLOAD_DIR = r"d:\Z-programs\jupyter\pdf_to_html_test\uploads"

# 1. Find the Shangri-La file
files = glob.glob(os.path.join(UPLOAD_DIR, "*Shangri-La*.pdf"))
if not files:
    print("No Shangri-La PDF found.")
    exit()

pdf_path = files[0]
print(f"Inspecting File: {os.path.basename(pdf_path)}")

# 2. Extract Data
try:
    pages_data = extract_structured_data(pdf_path)

    if not pages_data:
        print("No tables found at all.")
        exit()

    # 3. Inspect First Table
    first_page = pages_data[0]
    if not first_page:
        print("Page 1 has no tables.")
        exit()

    first_table = first_page[0]
    print(f"\n--- Page 1, Table 1 ({len(first_table)} rows) ---")

    # Print first 5 rows to see headers
    for i, row in enumerate(first_table[:8]):
        row_text = [cell["text"] for cell in row]
        print(f"Row {i}: {row_text}")

except Exception as e:
    print(f"Error extracting: {e}")

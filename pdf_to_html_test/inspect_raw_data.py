import json
import os
from extract_tables_with_style import extract_structured_data

# The file that had issues (Snapshot 2)
pdf_path = r"d:\Z-programs\Stop Sales Automation\3\pdfToJson\archive\2850\20260209_131538_Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 050226.pdf"

print(f"--- Extracting Raw Data from: {os.path.basename(pdf_path)} ---")

# Run the extraction (this returns the List[List[List[Dict]]] structure)
# Pages -> Grid/Table -> Rows -> Cells
pages_data = extract_structured_data(pdf_path, quiet=True)

if not pages_data:
    print("❌ No data extracted!")
    exit()

# Inspect the first page, first table
# Inspect Page 2 (where rooms usually are)
if len(pages_data) > 1:
    page_2_data = pages_data[1]
    table_data = page_2_data[0]
    print(f"\n--- INSPECTING PAGE 2 (ROOMS) ---")
    print(f"Rows in Page 2: {len(table_data)}")

    found_count = 0
    for i, row in enumerate(table_data):
        # Check first column for Room Name
        room_name = row[0]["text"]
        if "Deluxe" in room_name or "Twin" in room_name:
            print(f"\n[ROW {i}]")
            print(f"  Room Text: '{room_name}'")
            print(f"  Status Color: '{row[0]['bg_color']}'")
            found_count += 1
            if found_count >= 5:
                break
else:
    print("Only 1 page found.")

print("\n------------------------------------------------")
print("Notice:")
print("1. 'text': The cleaned text (e.g., 'Deluxe Room').")
print("2. 'bg_color': The hex code (e.g., '#ff0000' for Red/Closed).")
print("This STRUCTURED data is what we compare, NOT the HTML.")

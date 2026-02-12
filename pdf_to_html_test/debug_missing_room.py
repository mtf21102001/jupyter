from extract_tables_with_style import extract_structured_data
import os

base_dir = r"D:\Z-programs\jupyter\pdf_to_html_test\uploads"
f_old = os.path.join(
    base_dir, "Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 290126.pdf"
)

print(f"Inspecting: {os.path.basename(f_old)}")

# Extract Page 1 only
pages_data = extract_structured_data(f_old, quiet=True)
page1 = pages_data[0]

print(f"\n--- Page 1 Raw Rows ({len(page1)} extracted tables) ---")
found_deluxe = False
for table_idx, table in enumerate(page1):
    print(f"Table {table_idx}: {len(table)} rows")
    for row_idx, row in enumerate(table):
        # row is a list of cells {text, bg_color}
        # checking first cell for Room Name
        if not row:
            continue
        first_cell_text = row[0]["text"].strip()
        print(f"  Row {row_idx}: '{first_cell_text}'")

        if "Deluxe Room" in first_cell_text and "King Bed" in first_cell_text:
            found_deluxe = True
            print(f"    [FOUND!] -> Matches target room.")
            # Print full row details to check colors
            print(f"    Details: {row}")

if not found_deluxe:
    print("\n[CRITICAL] 'Deluxe Room (King Bed)' NOT FOUND in extracted rows!")
else:
    print(
        "\n[SUCCESS] Room found in raw extraction. Issue might be in filtering logic."
    )

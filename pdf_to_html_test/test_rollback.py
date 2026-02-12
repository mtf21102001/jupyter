from normalized_data_extractor import extract_and_group_by_month
import os

base_dir = r"D:\Z-programs\jupyter\pdf_to_html_test\uploads"
f_new = os.path.join(
    base_dir, "Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 050226.pdf"
)

print(f"Testing extraction on: {os.path.basename(f_new)}")
groups = extract_and_group_by_month(f_new)

if not groups:
    print("FAIL: No data extracted.")
else:
    print(f"SUCCESS: Extracted {len(groups)} months.")
    first_month = sorted(groups.keys())[0]
    print(f"  First Month ({first_month}): {len(groups[first_month])} rows.")

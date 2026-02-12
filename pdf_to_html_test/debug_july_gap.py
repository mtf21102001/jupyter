from extract_tables_with_style import extract_structured_data
import os
import re

base_dir = r"D:\Z-programs\jupyter\pdf_to_html_test\uploads"
f_old = os.path.join(
    base_dir, "Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 290126.pdf"
)

print(f"Inspecting July/Aug transition in: {os.path.basename(f_old)}")

pages_data = extract_structured_data(f_old, quiet=False)

# We expect July around Page 3 or 4. Let's scan all.
for p_idx, page in enumerate(pages_data):
    print(f"\n--- PAGE {p_idx + 1} ---")
    for t_idx, table in enumerate(page):
        # Check header rows for dates
        for r_idx, row in enumerate(table):
            # Extract just the text of the row to see if 31-Jul exists
            row_text = " | ".join([c["text"].replace("\n", "") for c in row])

            if "Jul" in row_text or "Aug" in row_text:
                print(f"Row {r_idx}: {row_text[:100]}...")

            # Check specifically for 31-Jul
            if "31-Jul" in row_text:
                print(f"  [FOUND 31-Jul] in row {r_idx}")

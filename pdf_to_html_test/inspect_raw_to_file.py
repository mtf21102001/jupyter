import json
import os
import pprint
from extract_tables_with_style import extract_structured_data

# The file that had issues
pdf_path = r"D:\Z-programs\jupyter\pdf_to_html_test\uploads\Shangri-La Rasa Sayang - RSR Jan 26 - May 26 Close out as of 23 Jan 2026....pdf"
# pdf_path = r"D:\Z-programs\jupyter\pdf_to_html_test\uploads\Shangri-La Rasa Sayang - RSR Feb 26 - May 26 Close out as of 04 Feb 2026....pdf"
# pdf_path = r"D:\Z-programs\jupyter\pdf_to_html_test\uploads\Shangri-La Golden Sands - GSH Jan 26 - May 26 Close out as of 23 Jan 202....pdf"
# pdf_path = r"D:\Z-programs\jupyter\pdf_to_html_test\uploads\Shangri-La Golden Sands - GSH Feb 26 - May 26 Close out as of 04 Feb 202....pdf"
# pdf_path = r"D:\Z-programs\jupyter\pdf_to_html_test\uploads\Pelangi Beach Resort - 05 FEB 2026 - Close Out  Free Sale Room Inventory....pdf"
# pdf_path = r"D:\Z-programs\jupyter\pdf_to_html_test\uploads\Anantara Desaru  - ADES_Stop Sell Chart as of 09 February 2026.pdf"
# pdf_path = r"D:\Z-programs\jupyter\pdf_to_html_test\uploads\Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 290126.pdf"

print(f"--- Extracting Data from: {os.path.basename(pdf_path)} ---")
print("This might take a few seconds...")

# Run the extraction
try:
    pages_data = extract_structured_data(pdf_path, quiet=True)
except Exception as e:
    print(f"ERROR: {e}")
    exit()

if not pages_data:
    print("❌ No data extracted!")
    exit()

output_file = "raw_data_dump.txt"
print(f"✅ Extraction Successful! Writing object to '{output_file}'...")

with open(output_file, "w", encoding="utf-8") as f:
    f.write("--- EXTRACTED DATA OBJECT (Python List of Lists) ---\n")
    f.write(f"Source PDF: {pdf_path}\n")
    f.write(f"Total Pages: {len(pages_data)}\n\n")

    # Use pprint for readable object structure
    f.write("pages_data = \n")
    pprint.pprint(pages_data, stream=f, width=120, compact=False)

print(f"\nDone! Open '{output_file}' to see the full structure.")

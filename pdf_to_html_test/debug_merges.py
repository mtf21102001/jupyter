import pdfplumber

pdf_path = r"d:\Z-programs\Stop Sales Automation\3\pdfToJson\archive\2850\20260209_131538_Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 050226.pdf"

with pdfplumber.open(pdf_path) as pdf:
    for i, page in enumerate(pdf.pages):
        tables = page.find_tables()
        if not tables:
            continue

        table = tables[0]
        # Check raw pdfplumber cells
        for c_idx, cell in enumerate(table.cells):
            txt = (page.crop(cell).extract_text() or "").replace("\n", " ").strip()
            # Check for the known merged pattern
            if "Deluxe Room (King Bed)" in txt and "Deluxe Room (Twin Bed)" in txt:
                print(f"!!! RAW PDFPLUMBER MERGE on Page {i + 1} !!!")
                print(f"Cell Index: {c_idx}, Y={cell[1]:.2f}, Text: {txt}")
                break

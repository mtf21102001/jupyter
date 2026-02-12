import pdfplumber

pdf_path = r"d:\Z-programs\Stop Sales Automation\3\pdfToJson\archive\2850\20260209_131538_Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 050226.pdf"

with pdfplumber.open(pdf_path) as pdf:
    for i, page in enumerate(pdf.pages):
        tables = page.find_tables()
        if not tables:
            continue

        # Look at the raw cells before my sorting
        for cell in tables[0].cells:
            txt = (page.crop(cell).extract_text() or "").strip()
            if "Deluxe" in txt:
                print(f"Page {i + 1} | Y_Top={cell[1]:.4f} | Text: {txt}")

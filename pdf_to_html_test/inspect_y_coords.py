import pdfplumber

pdf_path = r"d:\Z-programs\Stop Sales Automation\3\pdfToJson\archive\2850\20260209_131538_Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 050226.pdf"

with pdfplumber.open(pdf_path) as pdf:
    # Check multiple pages to find the discrepancy
    for page_num in range(3):
        print(f"\n--- Page {page_num + 1} ---")
        page = pdf.pages[page_num]
        tables = page.find_tables()
        if not tables:
            continue

        cells = sorted(tables[0].cells, key=lambda c: (c[1], c[0]))
        for c in cells:
            txt = str(page.crop(c).extract_text()).replace("\n", " ").strip()
            if "Deluxe" in txt or "Twin Towers View Room" in txt:
                print(f"Y={c[1]:.2f} | Text: {txt}")

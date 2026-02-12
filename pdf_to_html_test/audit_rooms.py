import pdfplumber

pdf_path = r"d:\Z-programs\Stop Sales Automation\3\pdfToJson\archive\2850\20260209_131538_Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 050226.pdf"

with pdfplumber.open(pdf_path) as pdf:
    for i, page in enumerate(pdf.pages):
        tables = page.find_tables()
        if not tables:
            continue

        cells = sorted(tables[0].cells, key=lambda c: (c[1], c[0]))
        room_cells = [
            c for c in cells if c[0] < 100
        ]  # Usually room names are first col

        for j in range(1, len(room_cells)):
            c1 = room_cells[j - 1]
            c2 = room_cells[j]
            delta = c2[1] - c1[1]

            t1 = (page.crop(c1).extract_text() or "").replace("\n", " ").strip()
            t2 = (page.crop(c2).extract_text() or "").replace("\n", " ").strip()

            if "Deluxe" in t1 or "Deluxe" in t2:
                if 0 < delta < 5:
                    print(
                        f"Page {i + 1} | Delta={delta:.4f} | Between '{t1}' and '{t2}'"
                    )

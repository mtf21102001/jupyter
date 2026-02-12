import pdfplumber

pdf_path = r"d:\Z-programs\Stop Sales Automation\3\pdfToJson\archive\2850\20260209_131538_Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 050226.pdf"

with pdfplumber.open(pdf_path) as pdf:
    for i, page in enumerate(pdf.pages):
        tables = page.find_tables()
        if not tables:
            continue

        table = tables[0]
        cells = sorted(table.cells, key=lambda c: (c[1], c[0]))

        # Look for the First column (rooms)
        room_cells = [c for c in cells if c[0] < 100]  # Adjust X as needed

        for j in range(1, len(room_cells)):
            c_prev = room_cells[j - 1]
            c_curr = room_cells[j]
            delta = c_curr[1] - c_prev[1]
            if 0 < delta < 4:
                txt_p = (page.crop(c_prev).extract_text() or "").strip()
                txt_c = (page.crop(c_curr).extract_text() or "").strip()
                print(
                    f"Page {i + 1}: Delta={delta:.4f} between '{txt_p}' and '{txt_c}'"
                )

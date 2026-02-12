import pdfplumber

pdf_path = r"d:\Z-programs\Stop Sales Automation\3\pdfToJson\archive\2850\20260209_131538_Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 050226.pdf"

with pdfplumber.open(pdf_path) as pdf:
    page = pdf.pages[1]  # Page 2
    tables = page.find_tables()
    table = tables[0]

    # We know Row 3 (index 2? no, index 3 if 0-based depends on header) is problematic.
    # From previous output: "DDeelluuxxee" was in [ROW 3] of the table data.
    # Let's just look for any cell with "DDeelluuxxee"

    target_cell = None

    # We need to find the cell relative to the table structure
    # Let's iterate raw cells and find the one with the mess
    for cell in table.cells:
        txt = page.crop(cell).extract_text() or ""
        if "DDeelluuxxee" in txt or "((KTwinign" in txt:
            target_cell = cell
            break

    if target_cell:
        print(f"Found Target Cell at {target_cell}")
        crop = page.crop(target_cell)
        chars = crop.chars

        print(f"Total Chars: {len(chars)}")
        print("--- Char Dump (First 30) ---")
        print(f"{'Text':<5} | {'Color':<10} | {'Font':<20} | {'Size':<6} | {'X0':<8}")
        for i, c in enumerate(chars[:30]):
            print(
                f"'{c['text']}'   | {str(c.get('non_stroking_color')):<10} | {c.get('fontname')[:20]:<20} | {c.get('size'):.2f}   | {c.get('x0'):.2f}"
            )
    else:
        print("Could not find the corrupted cell.")

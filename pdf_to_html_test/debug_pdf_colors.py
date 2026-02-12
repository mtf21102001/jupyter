import pdfplumber
import sys

# pdf_file = r"d:\Z-programs\Stop Sales Automation\pdfToJson\incoming\2026_WSL_Close_Out_as_of_200126.pdf"
pdf_file = r"D:\Z-programs\jupyter\pdf_to_html_test\pdfs\Traders Hotel Kuala Lumpur.pdf"

with pdfplumber.open(pdf_file) as pdf:
    p0 = pdf.pages[0]
    print(f"Page 1 size: {p0.width}x{p0.height}")

    # 1. Look for tables to find the Black Out Date cell location
    tables = p0.find_tables()
    if tables:
        # The legend is usually the first table
        table = tables[0]
        rows = table.extract()
        # "Black Out date" is in the 5th row (index 4)
        if len(rows) > 4:
            row_cells = table.rows[4].cells
            if len(row_cells) >= 2:
                # The label cell and the color sample cell
                label_cell = row_cells[0]
                sample_cell = row_cells[1]
                print(f"Label Cell BBox: {label_cell}")
                print(f"Sample Cell BBox: {sample_cell}")

                # Check what objects intersect with the sample cell center
                if sample_cell:  # check if not None
                    x0, top, x1, bottom = sample_cell
                    cx, cy = (x0 + x1) / 2, (top + bottom) / 2
                    print(f"Checking objects at center: {cx}, {cy}")

                    # Check rects
                    print("--- Rects ---")
                    for r in p0.rects:
                        if r["x0"] <= cx <= r["x1"] and r["top"] <= cy <= r["bottom"]:
                            print(
                                f"MATCH Rect: color={r.get('non_stroking_color')}, stroke={r.get('stroking_color')}, bbox={r['x0']},{r['top']},{r['x1']},{r['bottom']}"
                            )

                    # Check curves
                    print("--- Curves ---")
                    for c in p0.curves:
                        # Curves bbox
                        if c["x0"] <= cx <= c["x1"] and c["top"] <= cy <= c["bottom"]:
                            print(
                                f"MATCH Curve: color={c.get('non_stroking_color')}, stroke={c.get('stroking_color')}, fill={c.get('fill')}"
                            )

                    # Check lines?
                    print("--- Lines ---")
                    for l in p0.lines:
                        # Simple bbox check for lines
                        if l["x0"] <= cx <= l["x1"] and l["top"] <= cy <= l["bottom"]:
                            print(
                                f"MATCH Line: color={l.get('non_stroking_color')}, stroke={l.get('stroking_color')}"
                            )

                    # Check images
                    print("--- Images ---")
                    for img in p0.images:
                        if (
                            img["x0"] <= cx <= img["x1"]
                            and img["top"] <= cy <= img["bottom"]
                        ):
                            print(
                                f"MATCH Image: bbox={img['x0']},{img['top']},{img['x1']},{img['bottom']}"
                            )

import pdfplumber
import html
import sys
import os


def color_to_hex(color):
    """Converts a color tuple/list to a hex string."""
    if color is None:
        return None

    # Handle single value (Grayscale)
    if isinstance(color, (float, int)):
        val = float(color)
        if val > 1.0:
            val = val / 255.0
        val = max(0.0, min(1.0, val))
        gray = int(val * 255)
        return "#{:02x}{:02x}{:02x}".format(gray, gray, gray)

    # Handle RGB
    if len(color) == 3:
        r, g, b = color
        if (
            (isinstance(r, (int, float)) and r > 1)
            or (isinstance(g, (int, float)) and g > 1)
            or (isinstance(b, (int, float)) and b > 1)
        ):
            r = r / 255.0 if r > 1 else r
            g = g / 255.0 if g > 1 else g
            b = b / 255.0 if b > 1 else b
        r = max(0.0, min(1.0, r))
        g = max(0.0, min(1.0, g))
        b = max(0.0, min(1.0, b))
        return "#{:02x}{:02x}{:02x}".format(int(r * 255), int(g * 255), int(b * 255))

    # Handle CMYK
    if len(color) == 4:
        c, m, y, k = color
        if c > 1 or m > 1 or y > 1 or k > 1:
            c /= 255.0
            m /= 255.0
            y /= 255.0
            k /= 255.0
        r = (1 - c) * (1 - k)
        g = (1 - m) * (1 - k)
        b = (1 - y) * (1 - k)
        return "#{:02x}{:02x}{:02x}".format(int(r * 255), int(g * 255), int(b * 255))

    return None


def clean_cell_text(cell_crop):
    """
    Advanced text cleaning to handle 'Ghosting' (Double Text) in PDFs.
    1. Filters out white/invisible text.
    2. Deduplicates adjacent identical characters (DDeelluuxxee -> Deluxe).
    """
    try:
        chars = cell_crop.chars
        if not chars:
            return ""

        # 1. Filter out White/Invisible text (often ghosts)
        # Assuming white is (1,1,1) or close to it
        valid_chars = []
        for c in chars:
            color = c.get("non_stroking_color")
            # If color is White (1,1,1) or None (sometimes black), keep non-white
            if color == (1, 1, 1):
                continue  # Skip white text
            valid_chars.append(c)

        if not valid_chars:
            return ""

        # 2. Deduplicate based on proximity
        cleaned_text = ""
        last_char_text = None
        last_x = -999

        for char in valid_chars:
            txt = char["text"]
            x = char["x0"]

            # If same character and very close (within 0.5 pts), skip
            # (Traders Hotel ghost text is usually offset by ~0.1 - 0.3 pt)
            if last_char_text and txt == last_char_text and abs(x - last_x) < 0.5:
                continue

            cleaned_text += txt
            last_char_text = txt
            last_x = x

        return cleaned_text.strip()

    except Exception:
        return ""


def extract_structured_data(pdf_path, quiet=True):
    """
    Extracts structured data from PDF for database insertion.
    Returns: list of pages, where each page is a list of tables,
             and each table is a list of rows (list of cells).
             Each cell is a dict: {'text': str, 'bg_color': hex_str}
    """
    if not quiet:
        print(f"Processing structured data: {pdf_path}")
    extracted_pages = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            if not quiet:
                print(f"Processing Page {page_num + 1}")
            page_data = []

            # Find tables - Strategy 1: Default (Lines/Borders)
            # Use 'text' strategy for rows to handle missing lines in Traders PDF
            tables = page.find_tables(
                dict(
                    horizontal_strategy="text",
                    vertical_strategy="lines",
                    snap_y_tolerance=3,
                    join_y_tolerance=3,
                )
            )
            # CHECK QUALITY: If tables are found but they look empty/useless (e.g. just a header), discard them.
            if tables:
                # Approximate row count check (extracting full table is expensive, but necessary to be sure)
                # We can just check the bounding box or assume if it's very short it's bad.
                # Better: distinct vertical positions?
                # Let's just assume if we found < 5 tables and they are all small, it's bad.
                # Actually, simply: if the page has text but tables cover < 10% of height?
                # Simplest: "Ghost Table" usually means 1 table with 1-2 rows.
                try:
                    # Quick extraction to count rows of the first table
                    t0 = tables[0].extract()
                    if len(t0) < 5 or (len(t0) > 0 and len(t0[0]) < 2):
                        if not quiet:
                            print(
                                f"    [Page {page_num + 1}] Poor table structure (Rows: {len(t0)}, Cols: {len(t0[0]) if t0 else 0}). Discarding to try text strategy..."
                            )
                        tables = []
                except:
                    pass

            # Strategy 2: Fallback to text-only if lines are missing (Ghost Tables)
            if not tables:
                if not quiet:
                    print(
                        f"    [Page {page_num + 1}] No tables found with lines. Trying text strategy..."
                    )
                tables = page.find_tables(
                    dict(
                        horizontal_strategy="text",
                        vertical_strategy="text",
                        snap_y_tolerance=4,
                        join_y_tolerance=4,
                    )
                )

            # Strategy 3: Text/Whitespace alignment if still empty
            if not tables:
                if not quiet:
                    print(
                        f"    [Page {page_num + 1}] No tables found! Dumping first 100 chars of text to debug:"
                    )
                    raw_text = page.extract_text()
                    print(
                        f"    RAW TEXT SAMPLE: {raw_text[:100] if raw_text else 'EMPTY'}"
                    )
                    print(
                        f"    No tables found with lines on page {page_num + 1}, trying text alignment..."
                    )

                tables = page.find_tables(
                    table_settings={
                        "vertical_strategy": "text",
                        "horizontal_strategy": "text",
                        "intersection_x_tolerance": 50,  # Reverted from 500 to 50
                    }
                )

            if not tables:
                if not quiet:
                    print(f"  No tables found on page {page_num + 1}.")
                continue

            # Gather all drawing objects that could be backgrounds
            bg_objects = [
                r for r in page.rects if r.get("non_stroking_color") is not None
            ]
            bg_objects += [
                c for c in page.curves if c.get("non_stroking_color") is not None
            ]

            # Reverse order!
            bg_objects_reversed = list(reversed(bg_objects))

            for table_idx, table in enumerate(tables):
                if not quiet:
                    print(f"  Table {table_idx + 1}")
                table_data = []  # List of rows

                # FORCE WIDTH FIX: If we resorted to the "text" strategy (Step 3), the detected table
                # might be too narrow (missing 31-Jul). We trust the "rows" from find_tables, but
                # we want to ensure we capture ALL text on those rows.
                # Actually, find_tables returns a Table object. We can't easily mute it.
                # Instead, let's just grab the rows and RE-SCAN the page for text in those Y-ranges but FULL WIDTH.

                # cells = table.cells
                # ^ This restricts us to what find_tables saw.

                # NEW STRATEGY for Fallback:
                # 1. Take the Y-coordinates of the rows found by table.
                # 2. Crop the ENTIRE Page width for those Y-bands.
                # 3. Extract text from those full-width bands.

                # To distinguish if we are in "Fallback Mode", we can check if table.strategy matches 'text'
                # or just apply this to ALL tables in this script since it's "extract_tables_with_style".
                # But let's be safe: only do this if we are in the "text" strategy block (implied by context).

                # Let's rely on standard cells first.
                cells = table.cells
                if not cells:
                    continue

                sorted_cells = sorted(cells, key=lambda c: (c[1], c[0]))

                current_row_top = sorted_cells[0][1]
                rows = []
                current_row = []

                for cell in sorted_cells:
                    # Stricter tolerance (1.5) to handle tight Traders Hotel tables
                    if abs(cell[1] - current_row_top) > 1.5:
                        rows.append(current_row)
                        current_row = []
                        current_row_top = cell[1]
                    current_row.append(cell)
                rows.append(current_row)

                # --- NEW LOGIC: FORCE FULL WIDTH SCAN ---
                # Check if this table seems to be a "Ghost Table" (e.g. implicitly detected via text).
                # Heuristic: If it thinks it's narrower than 90% of page, suspicious.
                page_width = page.width
                rebuilt_rows = []

                # DEBUG PRINT
                # if not quiet:
                #     print(
                #         f"    Scanning {len(rows)} rows for FULL WIDTH text (Force Mode)..."
                #     )

                for r_idx, r_cells in enumerate(rows):
                    if not r_cells:
                        continue

                    # Get Y-bounds of this row
                    y_top = min(c[1] for c in r_cells)
                    y_bot = max(c[3] for c in r_cells)

                    # Define a bounding box for the WHOLE ROW (Full Width)
                    # x0=0, top=y_top, x1=page_width, bottom=y_bot
                    # But let's be careful not to merge unrelated text if the table is really small sidebar.
                    # For Traders, tables are always full width.
                    row_bbox = (0, y_top, page_width, y_bot)

                    # Extract words from this strip
                    try:
                        row_crop = page.crop(row_bbox)
                        # extract_words returns list of dicts: {'text':..., 'x0':..., 'doctop':...}
                        words = row_crop.extract_words(keep_blank_chars=True)

                        # Convert words back to cell-like tuples: (x0, top, x1, bottom)
                        # We use the original cell structure as a base, but REBUILD it from words.
                        new_row_cells = []
                        for w in words:
                            # We need (x0, top, x1, bottom). extract_words gives 'top' relative to crop?
                            # TEST RESULT: extract_words on a crop returns ABSOLUTE PAGE COORDINATES!
                            # So we DO NOT add y_top.
                            abs_top = w["top"]
                            abs_bot = w["bottom"]
                            # rect: x0, top, x1, bottom
                            new_row_cells.append((w["x0"], abs_top, w["x1"], abs_bot))

                        # If we found anything, use it. Otherwise fallback to original.
                        if new_row_cells:
                            rebuilt_rows.append(new_row_cells)
                        else:
                            rebuilt_rows.append(r_cells)

                    except Exception:
                        rebuilt_rows.append(r_cells)

                # Replace original rows with "Expanded" rows
                rows = rebuilt_rows
                # ----------------------------------------

                # Smart Column Alignment - Dominant Frequency Strategy
                # REVERTED: Back to using original table cells for alignment stability.
                all_raw_x0s = [c[0] for c in sorted_cells]

                clusters = []
                if all_raw_x0s:
                    all_raw_x0s.sort()
                    current_cluster = [all_raw_x0s[0]]
                    for x in all_raw_x0s[1:]:
                        if x - current_cluster[0] > 3:
                            clusters.append(current_cluster)
                            current_cluster = [x]
                        else:
                            current_cluster.append(x)
                    clusters.append(current_cluster)

                unique_x0s = []
                total_rows = len(rows)
                min_occurrence = max(2, int(total_rows * 0.1))

                for cl in clusters:
                    if len(cl) >= min_occurrence:
                        avg_x = sum(cl) / len(cl)
                        unique_x0s.append(avg_x)

                if not unique_x0s:
                    unique_x0s = [sum(cl) / len(cl) for cl in clusters]

                for row_cells in rows:
                    row_data = []  # List of structured cells
                    buckets = {i: [] for i in range(len(unique_x0s))}

                    for cell in row_cells:
                        cx0 = cell[0]
                        best_col = -1
                        min_dist = float("inf")
                        for i, col_x in enumerate(unique_x0s):
                            dist = abs(cx0 - col_x)
                            if dist < min_dist:
                                min_dist = dist
                                best_col = i
                        if best_col != -1:
                            buckets[best_col].append(cell)

                    for i in range(len(unique_x0s)):
                        bucket_cells = buckets[i]

                        if not bucket_cells:
                            row_data.append({"text": "", "bg_color": None})
                            continue

                        merged_text = ""
                        merged_bg_hex = None

                        for idx, cell_bbox in enumerate(bucket_cells):
                            if cell_bbox is None:
                                continue

                            x0, top, x1, bottom = cell_bbox
                            cell_center_x = (x0 + x1) / 2
                            cell_center_y = (top + bottom) / 2

                            if not merged_bg_hex:
                                found_bg_color = None
                                for obj in bg_objects_reversed:
                                    if (obj["x0"] <= cell_center_x <= obj["x1"]) and (
                                        obj["top"] <= cell_center_y <= obj["bottom"]
                                    ):
                                        found_bg_color = obj["non_stroking_color"]
                                        break
                                if found_bg_color is not None:
                                    merged_bg_hex = color_to_hex(found_bg_color)

                            try:
                                cell_crop = page.crop(cell_bbox)
                                # Use our custom cleaning function
                                current_text_span = clean_cell_text(cell_crop)
                                merged_text += current_text_span
                            except Exception:
                                continue

                            if idx < len(bucket_cells) - 1:
                                merged_text += " "

                        row_data.append(
                            {"text": merged_text.strip(), "bg_color": merged_bg_hex}
                        )

                    table_data.append(row_data)

                page_data.append(table_data)
            extracted_pages.append(page_data)

    return extracted_pages


def get_html_from_pdf(pdf_path):
    """Generates HTML string from PDF using structured extraction"""
    pages_data = extract_structured_data(pdf_path)

    html_content = """
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body { font-family: sans-serif; padding: 20px; background-color: #f0f0f0; }
            .page-container { background: white; padding: 20px; margin-bottom: 20px; box-shadow: 0 0 10px rgba(0,0,0,0.1); }
            table { border-collapse: collapse; margin-bottom: 20px; width: 100%; table-layout: fixed; }
            td { border: 1px solid #ccc; padding: 4px; font-size: 10px; word-wrap: break-word; }
        </style>
    </head>
    <body>
    """

    for i, page_tables in enumerate(pages_data):
        html_content += f'<div class="page-container"><h2>Page {i + 1}</h2>'
        if not page_tables:
            html_content += "<p>No tables detected on this page.</p>"

        for table_rows in page_tables:
            html_content += "<table>"
            for row in table_rows:
                html_content += "<tr>"
                for cell in row:
                    style = ""
                    if cell["bg_color"]:
                        style = f'style="background-color: {cell["bg_color"]};"'
                    html_content += f"<td {style}>{html.escape(cell['text'])}</td>"
                html_content += "</tr>"
            html_content += "</table>"
        html_content += "</div>"

    html_content += "</body></html>"
    return html_content


def extract_tables_with_styles(pdf_path, output_html_path):
    html_content = get_html_from_pdf(pdf_path)
    with open(output_html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"HTML generated at: {output_html_path}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        pdf_file = sys.argv[1]
        base_name = os.path.splitext(pdf_file)[0]
        output_file = base_name + ".html"
    else:
        pdf_file = r"d:\Z-programs\Stop Sales Automation\pdfToJson\incoming\2026_WSL_Close_Out_as_of_200126.pdf"
        output_file = r"d:\Z-programs\jupyter\pdf_to_html_test\output.html"

    try:
        extract_tables_with_styles(pdf_file, output_file)
    except Exception as e:
        print(f"Error: {e}")
        import traceback

        traceback.print_exc()
        input("Error occurred. Press Enter to exit...")

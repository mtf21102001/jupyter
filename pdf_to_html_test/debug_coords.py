import pdfplumber
import os

base_dir = r"D:\Z-programs\jupyter\pdf_to_html_test\uploads"
f_old = os.path.join(
    base_dir, "Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 290126.pdf"
)

print(f"Testing Coords in: {os.path.basename(f_old)}")

with pdfplumber.open(f_old) as pdf:
    p2 = pdf.pages[1]

    # Define a crop area: Top 100 to 200
    y_top = 100
    y_bot = 200
    crop = p2.crop((0, y_top, p2.width, y_bot))

    words = crop.extract_words(keep_blank_chars=True)
    if words:
        w = words[0]
        print(f"First word: '{w['text']}'")
        print(f"  Word Top: {w['top']}")
        print(f"  Crop y_top: {y_top}")

        # Check if coordinates are absolute or relative
        if w["top"] < 100:
            print("  CONCLUSION: Coordinates are RELATIVE to the crop.")
        else:
            print("  CONCLUSION: Coordinates are ABSOLUTE (relative to page).")
    else:
        print("No words found in crop region.")

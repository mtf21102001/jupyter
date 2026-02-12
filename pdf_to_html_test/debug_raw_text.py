import pdfplumber
import os

base_dir = r"D:\Z-programs\jupyter\pdf_to_html_test\uploads"
f_old = os.path.join(
    base_dir, "Traders Hotel Kuala Lumpur - 2026_WSL Close Out as of 290126.pdf"
)

print(f"Inspecting Text Layer of Page 2 in: {os.path.basename(f_old)}")

with pdfplumber.open(f_old) as pdf:
    p2 = pdf.pages[1]  # Page 2 is index 1

    print("\n--- RAW TEXT EXTRACTION (layout=False) ---")
    print(p2.extract_text(layout=False)[:500])  # First 500 chars

    print("\n--- RAW TEXT EXTRACTION (layout=True) ---")
    print(p2.extract_text(layout=True)[:1000])  # First 1000 chars to see headers

    print("\n--- CHECKING FOR '31-Jul' ---")
    text = p2.extract_text()
    if "31-Jul" in text:
        print("FOUND '31-Jul' in text layer!")
    else:
        print("NOT FOUND '31-Jul' in text layer. It might be an image or cropped out?")

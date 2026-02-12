import pdfplumber
import glob
import os

UPLOAD_DIR = r"d:\Z-programs\jupyter\pdf_to_html_test\uploads"
files = glob.glob(os.path.join(UPLOAD_DIR, "*Shangri-La*.pdf"))
pdf_path = files[0]

with pdfplumber.open(pdf_path) as pdf:
    print(f"--- Page 1 Text ---")
    print(pdf.pages[0].extract_text())

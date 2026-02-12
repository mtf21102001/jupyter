import pandas as pd
import os

source_file = r"D:\Z-programs\jupyter\kpi_1-2026.xlsx"
dest_file = r"D:\Z-programs\jupyter\kpi_1-2026.csv"

try:
    df = pd.read_excel(source_file)
    df.to_csv(dest_file, index=False, encoding="utf-8-sig")
    print(f"Successfully converted {source_file} to {dest_file}")
except Exception as e:
    print(f"Error converting file: {e}")

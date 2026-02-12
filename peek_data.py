import pandas as pd
import os

file_path = "Employee Survey.xlsx"
if os.path.exists(file_path):
    df = pd.read_excel(file_path)
    print("--- Columns ---")
    print(df.columns.tolist())
    print("\n--- Info ---")
    print(df.info())
    print("\n--- First 5 Rows ---")
    print(df.head())
else:
    print(f"File not found: {file_path}")

import pandas as pd
import numpy as np

# 1. Load the data (Tab-separated as confirmed)
file_path = "stockAndgift.csv"
print(f"Loading {file_path}...")
df = pd.read_csv(file_path, sep="\t")

# 2. Cleaning
# Strip names of columns
df.columns = [col.strip() for col in df.columns]

# Drop rows where "اسم الصنف" is NaN or just a placeholder like '0' or empty string
# We look for the column 'اسم الصنف'
item_col = "اسم الصنف"

# Initial cleaning: remove completely empty rows
df = df.dropna(how="all")

# Remove rows where item name is missing or looks like an empty placeholder
df = df[df[item_col].notna()]
df[item_col] = df[item_col].astype(str).str.strip()
df = df[df[item_col] != ""]
df = df[df[item_col] != "0"]

# Strip whitespace from all string columns
for col in df.select_dtypes(include=["object"]).columns:
    df[col] = df[col].astype(str).str.strip().replace("nan", "")

# Handle numeric columns
numeric_cols = ["رصيد اول المدة", "الوارد", "المنصرف", "المرتجعات", "الرصيد"]
for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

# Reset Index/ID
if "م" in df.columns:
    df["م"] = range(1, len(df) + 1)

# 3. Save Cleaned Files
print(f"Cleaned data has {len(df)} rows.")

cleaned_csv = "stockAndgift_cleaned.csv"
cleaned_xlsx = "stockAndgift_cleaned.xlsx"

df.to_csv(cleaned_csv, index=False, encoding="utf-8-sig")
try:
    df.to_excel(cleaned_xlsx, index=False)
    print(f"Generated: {cleaned_xlsx}")
except Exception as e:
    print(f"Excel error: {e}")

print(f"Generated: {cleaned_csv}")
print("Data cleaning completed successfully.")

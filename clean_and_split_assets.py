import pandas as pd
import os

# 1. Load the data
file_path = "fixed assets.csv"
print(f"Loading {file_path}...")
df = pd.read_csv(file_path)

# 2. Basic Cleaning
# Remove empty rows and whitespace in column names
df.columns = [col.strip() for col in df.columns]

# The file has a duplicate "اسم المستخدم" column, let's keep one or rename them
# If we look at the data, the second one might the same or slightly different.
# Let's check columns
cols = list(df.columns)
new_cols = []
seen = {}
for col in cols:
    if col in seen:
        seen[col] += 1
        new_cols.append(f"{col}_{seen[col]}")
    else:
        seen[col] = 1
        new_cols.append(col)
df.columns = new_cols

# Rename columns to English-Arabic mix for better handling
column_mapping = {
    "اسم الاصل": "Asset_Name",
    "نوع الاصل": "Asset_Type",
    "مواصفـــــاتــــه": "Specifications",
    "العدد": "Quantity",
    "اسم المستخدم": "User_Name",
    "الحالة": "Condition",
    "القسم": "Department",
    "المكان": "Location",
    "الطابق": "Floor",
    "اسم المستخدم_2": "User_Name_2",
}
df.rename(columns=column_mapping, inplace=True)

# Remove rows that are entirely empty or don't have an asset name
df = df.dropna(subset=["Asset_Name"])

# Clean text values (strip whitespace)
for col in df.select_dtypes(include=["object"]).columns:
    df[col] = df[col].str.strip()

# Standardize "Quantity" (العدد)
df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").fillna(1).astype(int)

# 3. Filter only requested columns
# User requested: الاسم (Asset_Name), الصفات (Specifications), القسم (Department)
requested_columns = ["Asset_Name", "Specifications", "Department"]
df_filtered = df[requested_columns].copy()

# 4. Handle specific asset types requested
asset_types = {
    "furniture": "اثاثات",
    "it_equipment": "كمبيوتر وطابعة",
    "machinery": "اجهزة ومعدات",
    "cooling": "تبريد",
    "decor": "تركيبات وديكور",
}

print("Splitting files by asset type (Filtered Columns)...")
for key, arabic_type in asset_types.items():
    # We still use the full 'df' to filter by 'Asset_Type', but save from 'df_filtered'
    mask = df["Asset_Type"] == arabic_type
    subset = df_filtered[mask]
    file_name = f"assets_{key}.csv"
    subset.to_csv(file_name, index=False, encoding="utf-8-sig")
    print(f"Generated: {file_name} ({len(subset)} rows)")

# 5. Save Master Cleaned Files
df_filtered.to_csv("fixed_assets_cleaned.csv", index=False, encoding="utf-8-sig")
try:
    df_filtered.to_excel("fixed_assets_cleaned.xlsx", index=False)
    print("Generated Master Excel: fixed_assets_cleaned.xlsx")
except Exception as e:
    print(f"Could not generate Excel: {e}")

print("\nDone! All simplified files generated successfully.")

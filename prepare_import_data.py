import pandas as pd


def prepare_for_db():
    try:
        # Load the original file (tab-separated as seen before)
        df = pd.read_csv("stockAndgift.csv", sep="\t")

        # 1. Clean column names
        df.columns = [col.strip() for col in df.columns]

        # 2. Keep only relevant columns for the "Add Gift" form
        # اسم الصنف -> gift_name
        # مواصفاته -> description
        # الرصيد -> quantity
        mapping = {
            "اسم الصنف": "gift_name",
            "مواصفاته": "description",
            "الرصيد": "quantity",
        }

        # Check if columns exist
        existing_cols = [col for col in mapping.keys() if col in df.columns]
        df = df[existing_cols].copy()
        df = df.rename(columns=mapping)

        # 3. Drop rows where gift_name is empty or just 0
        df = df.dropna(subset=["gift_name"])
        df["gift_name"] = df["gift_name"].astype(str).str.strip()
        df = df[df["gift_name"] != ""]
        df = df[df["gift_name"] != "0"]

        # 4. Clean description
        if "description" in df.columns:
            df["description"] = df["description"].fillna("").astype(str).str.strip()
            df["description"] = df["description"].replace("nan", "")

        # 5. Clean quantity (handle zeros and negatives)
        if "quantity" in df.columns:
            df["quantity"] = (
                pd.to_numeric(df["quantity"], errors="coerce").fillna(0).astype(int)
            )
            # Typically for "Add Gift", we don't want to import negative stock
            df["quantity"] = df["quantity"].apply(lambda x: x if x > 0 else 0)

        # 6. Save for DB import
        output_file = "gifts_to_import.csv"
        df.to_csv(output_file, index=False, encoding="utf-8-sig")

        print(f"✅ Created {output_file} with {len(df)} valid gifts.")
        print(f"Columns: {list(df.columns)}")

    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    prepare_for_db()

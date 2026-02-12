import pandas as pd


def generate_report():
    try:
        # 1. Load the assets
        df = pd.read_csv("import_assets_final.csv")

        # 2. Define the room mapping based on user edits
        mapping = {
            "فيصل (الدعم الفنى)": "الجراج (الدعم الفنى)",
            "فيصل (الاستقبال)": "الجراج (الاستقبال)",
            "فيصل (nan)": "الجراج",
            "فيصل": "الجراج",
            "الاول (nan)": "ميزانين",
            "ميزانين (nan)": "ميزانين",
        }

        # Apply mapping
        df["location_room"] = df["location_room"].replace(mapping)

        # 3. Clean up the data for display
        # Fill nans in description
        df["description_internal"] = (
            df["description_internal"].fillna("").replace("nan", "")
        )

        # Sort by room then asset name
        df = df.sort_values(by=["location_room", "asset_name_ar"])

        # 4. Export to Excel and CSV
        excel_output = "Assets_By_Room_Report.xlsx"
        csv_output = "Assets_By_Room_Report.csv"

        # Save as CSV
        df.to_csv(csv_output, index=False, encoding="utf-8-sig")

        # Save as Excel
        with pd.ExcelWriter(excel_output, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name="All Assets By Room", index=False)
            summary = df.groupby("location_room")["quantity"].sum().reset_index()
            summary.columns = ["Room Name", "Total Assets Count"]
            summary.to_excel(writer, sheet_name="Summary By Room", index=False)

        print(f"✅ Reports created: {excel_output} and {csv_output}")
        print(f"Total Assets: {df['quantity'].sum()}")
        print(f"Total Rooms: {df['location_room'].nunique()}")

    except Exception as e:
        print(f"❌ Error generating report: {e}")


if __name__ == "__main__":
    generate_report()

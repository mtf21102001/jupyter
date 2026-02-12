import pandas as pd
import numpy as np


def clean_assets_data():
    try:
        # 1. Read the file. It's tab-separated based on the view_file output.
        # Handling the multi-line header manually
        raw_df = pd.read_csv("fixed assets.csv", sep="\t", header=None)

        # Headers are in rows 0 and 1
        # Row 0: م, اسم الاصل, نوع الاصل, مواصفاته, العدد, الحالة, مكان التواجد (This is a merged cell usually)
        # Row 1: القسم, المكان, الطابق, اسم المستخدم

        # Define clean column names
        cols = [
            "id_num",
            "asset_name",
            "category",
            "description",
            "quantity",
            "condition",
            "department",
            "location",
            "floor",
            "user",
        ]

        # Data starts from row 2 (index 2)
        df = raw_df.iloc[2:].copy()
        df.columns = cols

        # 2. Basic Cleaning
        df = df.dropna(subset=["asset_name"])
        for col in df.columns:
            df[col] = df[col].astype(str).str.strip()

        # 3. Handle data types
        df["quantity"] = (
            pd.to_numeric(df["quantity"], errors="coerce").fillna(1).astype(int)
        )

        # 4. Extract Unique Entities for Import

        # Categories
        categories = df["category"].unique()
        categories_df = pd.DataFrame(
            {
                "name": categories,  # We'll use the same for both if English is missing
                "name_ar": categories,
                "description": "",
                "description_ar": "",
            }
        )
        categories_df.to_csv("import_categories.csv", index=False, encoding="utf-8-sig")

        # Rooms/Locations
        # We'll combine Location + Department to make it unique as seen in UI
        df["room_full_name"] = df["location"] + " - " + df["department"]
        # If they are the same, just use one
        df["room_full_name"] = df.apply(
            lambda x: x["location"]
            if x["location"] == x["department"]
            else f"{x['location']} ({x['department']})",
            axis=1,
        )

        rooms = df["room_full_name"].unique()
        rooms_df = pd.DataFrame(
            {
                "room_name": rooms,
                "room_name_ar": rooms,
                "warehouse": "Main Office",  # Default matching the UI image
            }
        )
        rooms_df.to_csv("import_rooms.csv", index=False, encoding="utf-8-sig")

        # Users
        users = df["user"].unique()
        users_df = pd.DataFrame({"full_name": users})
        users_df = users_df[users_df["full_name"] != ""]
        users_df.to_csv("import_users.csv", index=False, encoding="utf-8-sig")

        # 5. Final Assets Import File
        # Asset Name, Asset Name (Arabic), Category, Status, Location (Room), Quantity, Assigned To
        assets_for_import = pd.DataFrame(
            {
                "asset_name": df["asset_name"],  # Placeholder for English
                "asset_name_ar": df["asset_name"],
                "category": df["category"],
                "status": df["condition"],
                "location_room": df["room_full_name"],
                "quantity": df["quantity"],
                "assigned_to": df["user"],
                "description_internal": df["description"],  # Extra info
            }
        )

        assets_for_import.to_csv(
            "import_assets_final.csv", index=False, encoding="utf-8-sig"
        )

        print(f"✅ Processing Complete!")
        print(f"Items found: {len(df)}")
        print(f"Categories: {len(categories)}")
        print(f"Rooms: {len(rooms)}")
        print(f"Users: {len(users)}")
        print(
            f"Created: import_categories.csv, import_rooms.csv, import_users.csv, import_assets_final.csv"
        )

    except Exception as e:
        print(f"❌ Error during processing: {e}")


if __name__ == "__main__":
    clean_assets_data()

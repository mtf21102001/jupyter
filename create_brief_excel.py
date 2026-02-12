import pandas as pd

csv_path = r"D:\Z-programs\jupyter\kpi_1-2026.csv"
excel_path = r"D:\Z-programs\jupyter\kpi_1-2026_final.xlsx"

try:
    df = pd.read_csv(csv_path)

    # --- Create Brief Summary ---
    # Group by Date
    brief_df = (
        df.groupby("Date")
        .agg(
            {
                "Task Title": lambda x: " | ".join(x.unique()),  # Summary of tasks
                "Category": lambda x: ", ".join(
                    sorted(set(x.dropna()))
                ),  # Unique categories
                "time": "sum",  # Total minutes
            }
        )
        .reset_index()
    )

    # Calculate additional columns
    brief_df["Total Hours"] = (brief_df["time"] / 60).round(2)
    brief_df["Task Count"] = df.groupby("Date")["Task Title"].count().values

    # Rename for clarity
    brief_df.rename(
        columns={"Task Title": "Daily Tasks Summary", "time": "Total Minutes"},
        inplace=True,
    )

    # Reorder columns
    brief_df = brief_df[
        [
            "Date",
            "Total Minutes",
            "Total Hours",
            "Task Count",
            "Category",
            "Daily Tasks Summary",
        ]
    ]

    # --- Write to Excel ---
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        # Detailed Sheet
        df.to_excel(writer, sheet_name="Detailed Tasks", index=False)

        # Brief Sheet
        brief_df.to_excel(writer, sheet_name="Brief", index=False)

        # Adjust column widths (Basic auto-adjust approximation)
        for sheet in writer.sheets.values():
            for column in sheet.columns:
                max_length = 0
                column = [cell for cell in column]
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = max_length + 2
                # Cap width
                if adjusted_width > 100:
                    adjusted_width = 100
                if adjusted_width < 10:
                    adjusted_width = 10

                sheet.column_dimensions[column[0].column_letter].width = adjusted_width

    print(f"Successfully created Excel file: {excel_path}")
    print("Sheets: 'Detailed Tasks', 'Brief'")

except Exception as e:
    print(f"Error: {e}")

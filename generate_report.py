import pandas as pd
import os

# Define file paths
input_file = "Employee Survey - Sheet1.csv"
output_file = "Employee_Survey_Report_Premium.xlsx"


def generate_report():
    print(f"Reading {input_file}...")
    try:
        df = pd.read_csv(input_file)
    except FileNotFoundError:
        print(f"Error: {input_file} not found.")
        return

    # --- Data Cleaning ---
    # Clean Department names
    if "Department" in df.columns:
        df["Department"] = df["Department"].astype(str).str.strip().str.title()
        # Merge typical duplicates if needed (e.g. "Contracting" vs "Contracting Egypt")
        # For now, we will respect the distinct names but just strip whitespace.

    # Identify Score columns for calculation
    score_cols = [
        col
        for col in df.columns
        if col.startswith("Score_") or col.startswith("Overall_Satisfaction")
    ]

    # Convert scores to numeric, coercing errors to NaN
    for col in score_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Create Overview Dataframe
    print("Creating Overview...")
    if "Department" in df.columns:
        overview_df = df.groupby("Department")[score_cols].mean().reset_index()
        # Add a count column
        count_series = df["Department"].value_counts().reset_index()
        count_series.columns = ["Department", "Response Count"]
        overview_df = pd.merge(overview_df, count_series, on="Department")

        # Reorder columns to put Count after Department
        cols = list(overview_df.columns)
        cols.remove("Response Count")
        cols.insert(1, "Response Count")
        overview_df = overview_df[cols]
    else:
        overview_df = df[score_cols].mean().to_frame().T
        overview_df.insert(0, "Department", "All")

    # Round numeric values
    overview_df = overview_df.round(2)
    df = df.round(2)

    # --- Excel Generation ---
    print(f"Generating {output_file}...")

    with pd.ExcelWriter(output_file, engine="xlsxwriter") as writer:
        workbook = writer.book

        # Define Styles
        header_format = workbook.add_format(
            {
                "bold": True,
                "text_wrap": True,
                "valign": "center",
                "fg_color": "#203A43",  # Dark Slate
                "font_color": "#FFFFFF",
                "border": 1,
                "align": "center",
            }
        )

        row_format_even = workbook.add_format(
            {"bg_color": "#f2f2f2", "border": 1, "align": "left"}
        )
        row_format_odd = workbook.add_format(
            {"bg_color": "#ffffff", "border": 1, "align": "left"}
        )
        number_format = workbook.add_format(
            {"border": 1, "align": "center"}
        )  # For scores

        def check_conditional_formatting(worksheet, df_curr, sheet_name):
            # Apply 3-color scale to Score columns
            # Find column indices for score columns
            for col_num, col_name in enumerate(df_curr.columns):
                if col_name in score_cols:
                    # Excel columns are 0-indexed in xlsxwriter
                    worksheet.conditional_format(
                        1,
                        col_num,
                        len(df_curr),
                        col_num,
                        {
                            "type": "3_color_scale",
                            "min_color": "#ff9999",  # Redish
                            "mid_color": "#ffffcc",  # Yellowish
                            "max_color": "#99ff99",  # Greenish
                        },
                    )

        def format_worksheet(worksheet, df_curr):
            # Set Layout
            worksheet.set_zoom(90)

            # Write Headers
            for col_num, value in enumerate(df_curr.columns):
                worksheet.write(0, col_num, value, header_format)

            # Write Data with alternating colors
            for row_num, row_data in enumerate(df_curr.values):
                current_format = row_format_even if row_num % 2 == 0 else row_format_odd
                for col_num, cell_value in enumerate(row_data):
                    # Check if value is numeric for alignment
                    if isinstance(cell_value, (int, float)):
                        worksheet.write(row_num + 1, col_num, cell_value, number_format)
                    else:
                        worksheet.write(
                            row_num + 1, col_num, cell_value, current_format
                        )

            # Auto-fit columns (approximate)
            for i, col in enumerate(df_curr.columns):
                # Calculate max length of data and header
                # Limit max width to avoid excessively wide columns
                max_len = (
                    max(df_curr[col].astype(str).apply(len).max(), len(str(col))) + 2
                )
                worksheet.set_column(i, i, min(max_len, 50))

        # 1. Write Overview Sheet
        overview_df.to_excel(writer, sheet_name="Overview", index=False)
        ws_overview = writer.sheets["Overview"]
        format_worksheet(ws_overview, overview_df)
        check_conditional_formatting(ws_overview, overview_df, "Overview")

        # 2. Write All Data Sheet
        df.to_excel(writer, sheet_name="All Data", index=False)
        ws_all = writer.sheets["All Data"]
        format_worksheet(ws_all, df)
        check_conditional_formatting(ws_all, df, "All Data")

        # 3. Write Department Sheets
        if "Department" in df.columns:
            departments = df["Department"].unique()
            for dept in departments:
                # Excel sheet names len < 31 chars and no invalid chars
                safe_name = (
                    str(dept)[:30]
                    .replace(":", "")
                    .replace("/", "")
                    .replace("\\", "")
                    .replace("?", "")
                    .replace("*", "")
                    .replace("[", "")
                    .replace("]", "")
                )
                if not safe_name:
                    safe_name = "Unknown"

                dept_df = df[df["Department"] == dept]
                dept_df.to_excel(writer, sheet_name=safe_name, index=False)
                ws_dept = writer.sheets[safe_name]
                format_worksheet(ws_dept, dept_df)
                check_conditional_formatting(ws_dept, dept_df, safe_name)

    print(f"Successfully created {output_file}")


if __name__ == "__main__":
    generate_report()

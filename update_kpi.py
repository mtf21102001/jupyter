import pandas as pd
from datetime import datetime

file_path = "kpi_1-2026.xlsx"

# Load existing data
try:
    df = pd.read_excel(file_path)
    print(f"Loaded {len(df)} rows from {file_path}")
except FileNotFoundError:
    print("File not found, creating new.")
    df = pd.DataFrame(
        columns=[
            "Date",
            "Task Title",
            "Category",
            "Description",
            "time",
            "Status",
            "range time",
            "Notes",
        ]
    )

# Define new task
new_task = {
    "Date": datetime(2026, 1, 25),
    "Task Title": "Employee Survey Excel Report",
    "Category": "Data Analysis & Automation",
    "Description": "Analyzed survey data, created implementation plan, and developed a Python script to generate a premium multi-sheet Excel report with styling and conditional formatting.",
    "time": 480.0,  # 8 hours
    "Status": "Completed",
    "range time": "1 day",
    "Notes": "Python, Pandas, Automation",
}

# Append new task
df = pd.concat([df, pd.DataFrame([new_task])], ignore_index=True)

# Save back to Excel
# Note: Using openpyxl explicitly to ensure compatibility
df.to_excel(file_path, index=False, engine="openpyxl")

print(f"Added task: {new_task['Task Title']}")
print(f"Total rows: {len(df)}")

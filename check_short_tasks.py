import pandas as pd

file_path = r"D:\Z-programs\jupyter\kpi_1-2026.csv"

try:
    df = pd.read_csv(file_path)
    # Filter tasks < 15 minutes
    short_tasks = df[df["time"] < 15]

    if not short_tasks.empty:
        print(f"Found {len(short_tasks)} tasks less than 15 minutes:")
        print(short_tasks[["Date", "Task Title", "time"]].to_string(index=False))
    else:
        print("No tasks found less than 15 minutes.")

except Exception as e:
    print(f"Error: {e}")

import pandas as pd

file_path = r"D:\Z-programs\jupyter\kpi_1-2026.bak.csv"

try:
    df = pd.read_csv(file_path)

    # Check for duplicate titles
    # normalize titles just in case (strip)
    df["Task Title Normalized"] = df["Task Title"].astype(str).str.strip()

    dups = df[df.duplicated(subset=["Task Title Normalized"], keep=False)]

    if not dups.empty:
        print(f"Found {len(dups)} tasks with duplicate titles:")
        # Group by title to show them together
        grouped = dups.groupby("Task Title Normalized")
        for title, group in grouped:
            print(f"\nTitle: '{title}' (Count: {len(group)})")
            print(group[["Description", "time"]].to_string(index=False))
            print("-" * 20)
    else:
        print("No exact duplicate task titles found.")

except Exception as e:
    print(f"Error: {e}")

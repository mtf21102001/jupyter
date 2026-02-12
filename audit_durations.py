import pandas as pd

# Use backup because it has the original UNSPLIT durations
file_path = r"D:\Z-programs\jupyter\kpi_1-2026.bak.csv"

try:
    df = pd.read_csv(file_path)
    df["time"] = pd.to_numeric(df["time"], errors="coerce").fillna(0.0)

    # Sort by time descending
    top_tasks = df.sort_values(by="time", ascending=False).head(15)

    print("--- Top 15 Longest Tasks ---")
    print(top_tasks[["Task Title", "time", "Description"]].to_string(index=False))

    # Stats
    print("\n--- Stats ---")
    print(f"Total Tasks: {len(df)}")
    print(f"Tasks > 3 hours (180 mins): {len(df[df['time'] > 180])}")
    print(f"Average Duration: {df['time'].mean():.2f} mins")

except Exception as e:
    print(f"Error: {e}")

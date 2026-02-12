import pandas as pd

file_path = r"D:\Z-programs\jupyter\kpi_1-2026.csv"

try:
    df = pd.read_csv(file_path)
    # Group by Date and sum 'time'
    daily_stats = df.groupby("Date")["time"].sum()

    # Convert to hours
    daily_hours = daily_stats / 60

    print("--- Daily Work Hours Analysis ---")
    print(daily_hours)
    print("\n-------------------------------")
    print(f"Minimum Hours: {daily_hours.min():.2f}")
    print(f"Maximum Hours: {daily_hours.max():.2f}")
    print(f"Average Hours: {daily_hours.mean():.2f}")
    print(f"Total Days: {len(daily_hours)}")

except Exception as e:
    print(f"Error: {e}")

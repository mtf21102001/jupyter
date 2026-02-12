import pandas as pd
import numpy as np

backup_path = r"D:\Z-programs\jupyter\kpi_1-2026.bak.csv"
output_path = r"D:\Z-programs\jupyter\kpi_1-2026.bak.csv"

# Target: 23 Days of 9 hours
TARGET_DAYS = 23
MINUTES_PER_DAY = 9 * 60  # 540
TARGET_TOTAL_MINUTES = TARGET_DAYS * MINUTES_PER_DAY  # 12420

try:
    df = pd.read_csv(backup_path)
    df["time"] = pd.to_numeric(df["time"], errors="coerce").fillna(0.0)

    current_total = df["time"].sum()

    if current_total == 0:
        print("Total time is 0, cannot stretch.")
        exit(1)

    multiplier = TARGET_TOTAL_MINUTES / current_total

    print(f"Current Total: {current_total} mins")
    print(f"Target Total: {TARGET_TOTAL_MINUTES} mins")
    print(f"Multiplier: {multiplier:.4f}")

    # Apply multiplier
    df["time"] = df["time"] * multiplier

    # Round to 2 decimal places to avoid floating point ugliness, but keep precision high enough
    df["time"] = df["time"].round(2)

    new_total = df["time"].sum()
    print(f"New Total: {new_total} mins")

    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    print("Tasks stretched and saved to backup.")

except Exception as e:
    print(f"Error: {e}")

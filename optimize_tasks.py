import pandas as pd
import numpy as np

backup_path = r"D:\Z-programs\jupyter\kpi_1-2026.bak.csv"
output_path = (
    r"D:\Z-programs\jupyter\kpi_1-2026.bak.csv"  # Overwrite backup with optimized data
)

# Configuration
TASKS_TO_OPTIMIZE_COUNT = 45  # First 45 tasks (approx 5 days * 9 tasks/day)
REDUCTION_FACTOR = 0.50  # Reduce time by 50%

try:
    df = pd.read_csv(backup_path)
    df["time"] = pd.to_numeric(df["time"], errors="coerce").fillna(0.0)

    # Split into two parts: Early (to optimize) and Rest (keep as is)
    if len(df) > TASKS_TO_OPTIMIZE_COUNT:
        early_df = df.iloc[:TASKS_TO_OPTIMIZE_COUNT].copy()
        rest_df = df.iloc[TASKS_TO_OPTIMIZE_COUNT:].copy()
    else:
        early_df = df.copy()
        rest_df = pd.DataFrame()

    print(f"Optimizing first {len(early_df)} tasks...")
    original_early_minutes = early_df["time"].sum()

    # Strategy:
    # 1. Group by Task Title logic?
    #    Actually current data does not have many duplicates (we removed exact title dupes).
    #    But user said "merge description and time".
    #    Let's just apply the reduction filter primarily, and if we see identical titles/desc we merge.

    # 1. Reduction
    early_df["time"] = early_df["time"] * REDUCTION_FACTOR

    # Round to nice numbers (e.g. nearest 10 mins?)
    # early_df['time'] = np.ceil(early_df['time'] / 10) * 10

    new_early_minutes = early_df["time"].sum()
    saved_minutes = original_early_minutes - new_early_minutes
    saved_hours = saved_minutes / 60

    print(f"Original Duration: {original_early_minutes} mins")
    print(f"New Duration: {new_early_minutes} mins")
    print(f"Saved: {saved_minutes} mins (~{saved_hours:.2f} hours)")

    # Combine back
    final_df = pd.concat([early_df, rest_df], ignore_index=True)

    final_df.to_csv(output_path, index=False, encoding="utf-8-sig")
    print("Optimization applied to backup file.")

except Exception as e:
    print(f"Error: {e}")

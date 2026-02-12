import pandas as pd

backup_path = r"D:\Z-programs\jupyter\kpi_1-2026.bak.csv"

try:
    df = pd.read_csv(backup_path)
    original_len = len(df)

    # Drop rows where ALL elements are NaN (or just essential ones)
    # df.dropna(how='all', inplace=True)
    # Better to drop if Task Title or Time is NaN, as those are critical
    df.dropna(subset=["Task Title"], inplace=True)

    new_len = len(df)

    if original_len != new_len:
        df.to_csv(backup_path, index=False, encoding="utf-8-sig")
        print(f"Removed {original_len - new_len} empty/invalid rows.")
        print(f"New total: {new_len}")
    else:
        print("No rows removed.")

except Exception as e:
    print(f"Error: {e}")

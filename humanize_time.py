import pandas as pd
import numpy as np

backup_path = r"D:\Z-programs\jupyter\kpi_1-2026.bak.csv"
output_path = r"D:\Z-programs\jupyter\kpi_1-2026.bak.csv"  # Overwrite backup

# Target: 23 Days of 9 hours
TARGET_TOTAL_MINUTES = 23 * 9 * 60  # 12420


def round_to_nearest_5(x):
    return int(round(x / 5.0) * 5.0)


try:
    df = pd.read_csv(backup_path)
    df["time"] = pd.to_numeric(df["time"], errors="coerce").fillna(0.0)

    # 1. First Pass: Round all to nearest 5
    # Ensure min task is 5 mins
    df["time"] = df["time"].apply(lambda x: max(5, round_to_nearest_5(x)))

    current_total = df["time"].sum()
    diff = TARGET_TOTAL_MINUTES - current_total

    print(f"Rounded Total: {current_total}")
    print(f"Target Total: {TARGET_TOTAL_MINUTES}")
    print(f"Difference to bridge: {diff}")

    # 2. Adjust to hit target exact
    # We need to add/remove 'diff' amount using chunks of 5
    # We will distribute this difference across tasks

    if diff != 0:
        # Number of 5-min chunks to add/remove
        chunks = int(abs(diff) / 5)
        sign = 1 if diff > 0 else -1

        # We'll just iterate through rows and add/sub 5 until chunks are gone
        # To be fair, let's distribute it or just loop
        # Since the difference is likely small relative to total tasks, linear loop is fine

        row_indices = df.index.tolist()
        import random
        # random.seed(42) # Deterministic results if needed, but linear is clearer for "filling gaps"

        # Actually random is better to avoid bunching changes

        chk_count = 0
        while chk_count < chunks:
            # Pick a random task
            # If subtracting, make sure we don't go below 5 or 0
            idx = random.choice(row_indices)

            if sign == 1:  # Adding
                df.at[idx, "time"] += 5
                chk_count += 1
            else:  # Subtracting
                current_val = df.at[idx, "time"]
                if current_val > 5:  # Ensure we don't reduce below 5
                    df.at[idx, "time"] -= 5
                    chk_count += 1
                # If current_val <= 5, we skip and pick another

    final_total = df["time"].sum()
    print(f"Final Adjusted Total: {final_total}")

    if final_total != TARGET_TOTAL_MINUTES:
        print(
            "WARNING: Could not perfectly match target (maybe ran out of tasks to reduce?)"
        )

    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    print("Tasks humanized (multiples of 5) and saved to backup.")

except Exception as e:
    print(f"Error: {e}")

import pandas as pd
from datetime import datetime, timedelta, time

# Config
backup_path = r"D:\Z-programs\jupyter\kpi_1-2026.bak.csv"
output_path = r"D:\Z-programs\jupyter\kpi_1-2026.csv"
start_date = datetime(2026, 1, 1).date()  # Start from Jan 1
max_daily_minutes = 9.0 * 60  # 540 minutes target


def is_working_day(d):
    if d.weekday() == 4:  # Friday
        return False

    if d.weekday() == 5:  # Saturday
        ref_date = datetime(2026, 1, 31).date()
        delta = d - ref_date
        weeks_diff = delta.days // 7
        is_off = weeks_diff % 2 == 0
        return not is_off

    return True


def get_next_working_day(d):
    next_d = d + timedelta(days=1)
    while not is_working_day(next_d):
        next_d += timedelta(days=1)
    return next_d


def format_time_range(start_min_total, end_min_total):
    base_start = 9 * 60
    s_min = base_start + start_min_total
    e_min = base_start + end_min_total

    s_h = int(s_min // 60)
    s_m = int(s_min % 60)
    e_h = int(e_min // 60)
    e_m = int(e_min % 60)

    return f"{s_h:02d}:{s_m:02d}-{e_h:02d}:{e_m:02d}"


try:
    df = pd.read_csv(backup_path)
    df["time"] = pd.to_numeric(df["time"], errors="coerce").fillna(0.0)

    new_rows = []

    current_date = start_date
    if not is_working_day(current_date):
        current_date = get_next_working_day(current_date)

    current_day_minutes_filled = 0
    jan_days_filled = set()

    # Pre-process tasks into a queue
    task_queue = []
    for _, row in df.iterrows():
        # Ensure we start with pure integers
        row["time"] = int(round(float(row["time"])))
        task_queue.append(row)

    task_idx = 0
    while task_idx < len(task_queue):
        row = task_queue[task_idx]
        task_duration = int(row["time"])

        # Calculate how much space is left in current day
        remaining_capacity = int(max_daily_minutes - current_day_minutes_filled)

        if remaining_capacity <= 0:  # Should not match unless exact 0, but safety check
            current_date = get_next_working_day(current_date)
            current_day_minutes_filled = 0
            remaining_capacity = int(max_daily_minutes)

        if task_duration <= remaining_capacity:
            # Task fits
            range_str = format_time_range(
                current_day_minutes_filled, current_day_minutes_filled + task_duration
            )

            new_row = row.copy()
            new_row["Date"] = current_date.strftime("%Y-%m-%d")
            new_row["range time"] = range_str
            new_row["time"] = task_duration

            new_rows.append(new_row)

            current_day_minutes_filled += task_duration
            if current_date.month == 1 and current_date.year == 2026:
                jan_days_filled.add(current_date)

            # Move to next task
            task_idx += 1

        else:
            # Task does not fit, split it
            # Part 1: Fill remaining capacity
            part1_duration = remaining_capacity

            range_str = format_time_range(
                current_day_minutes_filled, current_day_minutes_filled + part1_duration
            )

            new_row = row.copy()
            new_row["Date"] = current_date.strftime("%Y-%m-%d")
            new_row["range time"] = range_str
            new_row["time"] = part1_duration
            new_row["Task Title"] = str(row["Task Title"]) + " (Part 1)"

            new_rows.append(new_row)
            jan_days_filled.add(current_date)  # current day is definitely full now

            # Part 2 remains for next iteration
            remaining_duration = int(task_duration - part1_duration)

            current_date = get_next_working_day(current_date)
            current_day_minutes_filled = 0

            # Update the task row in the queue
            task_queue[task_idx]["time"] = remaining_duration
            # Mark it as Part 2 or Cont
            if "(Part" not in str(task_queue[task_idx]["Task Title"]):
                task_queue[task_idx]["Task Title"] = (
                    str(task_queue[task_idx]["Task Title"]) + " (Cont.)"
                )

    new_df = pd.DataFrame(new_rows)
    # Ensure final column is int
    new_df["time"] = new_df["time"].astype(int)
    new_df.to_csv(output_path, index=False, encoding="utf-8-sig")

    # --- Analysis for January ---
    total_jan_working_days = 0
    jan_date = datetime(2026, 1, 1).date()
    while jan_date.month == 1:
        if is_working_day(jan_date):
            total_jan_working_days += 1
        jan_date += timedelta(days=1)

    filled_jan_days_count = len(jan_days_filled)
    missing_jan_days = total_jan_working_days - filled_jan_days_count

    last_filled_date = new_df["Date"].max()

    print(f"Redistributed tasks from {start_date} to {last_filled_date}.")
    print(f"--- January 2026 Analysis ---")
    print(f"Total Working Days in Jan: {total_jan_working_days}")
    print(f"Days Filled with current tasks: {filled_jan_days_count}")
    print(f"MISSING DAYS in Jan: {missing_jan_days}")

except Exception as e:
    print(f"Error: {e}")

import pandas as pd
import os

backup_path = r"D:\Z-programs\jupyter\kpi_1-2026.bak.csv"

# New tasks derived from PROJECT_CYCLE.md
# User said it took 3-4 days.
# We target ~30 hours total.
# 8 tasks -> ~225 mins each (3.75 hours).
# Let's mix it up slightly.

new_tasks = [
    # Cycle A
    {
        "Task Title": "AI Cycle: Input & Orchestration",
        "Category": "Development",
        "Description": "Implement run_full_cycle.py to handle file inputs for AI processing.",
        "time": 200.0,
        "Status": "Completed",
        "range time": "",
        "Notes": "Cycle A",
    },
    {
        "Task Title": "AI Cycle: Gemini Extraction Integration",
        "Category": "Development",
        "Description": "Implement extractor.py to send documents to Gemini API and parse JSON response.",
        "time": 240.0,
        "Status": "Completed",
        "range time": "",
        "Notes": "Cycle A",
    },
    {
        "Task Title": "AI Cycle: Master DB Mapping Logic",
        "Category": "Development",
        "Description": "Implement mapper.py to fuzzy match extracted names with hotels_master.csv.",
        "time": 240.0,
        "Status": "Completed",
        "range time": "",
        "Notes": "Cycle A",
    },
    {
        "Task Title": "AI Cycle: Delta Engine Implementation",
        "Category": "Development",
        "Description": "Implement delta_engine.py to compare yesterday vs today and find status changes.",
        "time": 220.0,
        "Status": "Completed",
        "range time": "",
        "Notes": "Cycle A",
    },
    # Cycle B
    {
        "Task Title": "Rule-Based: Config & Identification",
        "Category": "Development",
        "Description": "Implement main.py to identify hotels and load specific JSON configs.",
        "time": 200.0,
        "Status": "Completed",
        "range time": "",
        "Notes": "Cycle B",
    },
    {
        "Task Title": "Rule-Based: PDF Extraction Logic",
        "Category": "Development",
        "Description": "Implement src/extractor.py using pdfplumber with coordinate/color rules.",
        "time": 260.0,
        "Status": "Completed",
        "range time": "",
        "Notes": "Cycle B",
    },
    {
        "Task Title": "Rule-Based: Snapshot Comparison",
        "Category": "Development",
        "Description": "Implement src/comparer.py to load previous snapshots and detect changes.",
        "time": 200.0,
        "Status": "Completed",
        "range time": "",
        "Notes": "Cycle B",
    },
    # General
    {
        "Task Title": "Reporting & Email Automation",
        "Category": "Development",
        "Description": "Implement unified reporting and mailer modules for both cycles.",
        "time": 180.0,
        "Status": "Completed",
        "range time": "",
        "Notes": "Shared",
    },
    {
        "Task Title": "Documentation & Lifecycle Review",
        "Category": "Documentation",
        "Description": "Write PROJECT_CYCLE.md explaining the two approaches.",
        "time": 120.0,
        "Status": "Completed",
        "range time": "",
        "Notes": "Shared",
    },
]

try:
    if os.path.exists(backup_path):
        df = pd.read_csv(backup_path)
        print(f"Original tasks: {len(df)}")
    else:
        print("Backup file not found!")
        exit(1)

    new_df = pd.DataFrame(new_tasks)

    # Align columns
    for col in df.columns:
        if col not in new_df.columns:
            new_df[col] = ""

    # Append
    combined_df = pd.concat([df, new_df], ignore_index=True)

    combined_df.to_csv(backup_path, index=False, encoding="utf-8-sig")
    print(f"New tasks added: {len(new_tasks)}")
    print(f"Total tasks now: {len(combined_df)}")
    print(f"Updated {backup_path}")

except Exception as e:
    print(f"Error: {e}")

import json
import sys
import os
import calendar
from datetime import datetime
import shutil


def orchestrate_snapshots(filepath, hotel_name, start_month, start_year):
    if not os.path.exists(filepath):
        print(f"Error: File '{filepath}' not found.")
        return

    try:
        # 1. Setup Hotel Root
        safe_hotel_name = "".join(
            [c if c.isalnum() or c in " _-" else "_" for c in hotel_name]
        ).strip()
        hotel_root = os.path.join(os.getcwd(), safe_hotel_name)
        os.makedirs(hotel_root, exist_ok=True)

        # 2. Create Timestamped Snapshot Folder
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        snippet = os.path.basename(filepath).replace(".json", "")
        snapshot_name = f"Snapshot_{timestamp}_{snippet}"
        snapshot_path = os.path.join(hotel_root, "Snapshots", snapshot_name)
        monthly_dir = os.path.join(snapshot_path, "MonthlyReports")

        os.makedirs(monthly_dir, exist_ok=True)

        # 3. Partition Data
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, list):
            print("Error: JSON format is not a list of pages.")
            return

        print(f"\n[ORCHESTRATOR] Processing: {os.path.basename(filepath)}")
        print(f"[ORCHESTRATOR] Hotel: {hotel_name}")
        print(f"[ORCHESTRATOR] Snapshot: {snapshot_name}\n")

        current_month = start_month
        current_year = start_year
        manifest = []

        for p_idx, page_data in enumerate(data):
            month_name = calendar.month_name[current_month]
            filename = f"{p_idx + 1:02d}-{month_name}-{current_year}.json"
            file_path = os.path.join(monthly_dir, filename)

            with open(file_path, "w", encoding="utf-8") as out:
                json.dump(page_data, out, indent=2)

            manifest.append(
                {"month": month_name, "year": current_year, "file": filename}
            )
            print(f"  -> Saved: {filename}")

            current_month += 1
            if current_month > 12:
                current_month = 1
                current_year += 1

        # 4. Update Registry
        registry_path = os.path.join(hotel_root, "registry.json")
        registry = []
        if os.path.exists(registry_path):
            with open(registry_path, "r", encoding="utf-8") as rf:
                registry = json.load(rf)

        entry = {
            "snapshot_id": snapshot_name,
            "timestamp": datetime.now().isoformat(),
            "original_file": os.path.basename(filepath),
            "start_date": f"{start_month:02d}-{start_year}",
            "months_count": len(manifest),
            "path": snapshot_path,
        }
        registry.append(entry)

        with open(registry_path, "w", encoding="utf-8") as wf:
            json.dump(registry, wf, indent=2)

        print(f"\n[SUCCESS] Snapshot registered. Sequence number: {len(registry)}")
        print(f"This is snapshot #{len(registry)} for {hotel_name}.")

        if len(registry) == 1:
            print("NOTE: This is your FIRST snapshot (Baseline).")
        else:
            print(
                f"NOTE: This is snapshot #{len(registry)}. You can now compare it with snapshot #1."
            )

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Orchestrate hotel report snapshots.")
    parser.add_argument("file", help="Path to the JSON dump file")
    parser.add_argument("--hotel", required=True, help="Hotel Name")
    parser.add_argument(
        "--start", required=True, help="Starting month and year (MM-YYYY)"
    )

    args = parser.parse_args()

    try:
        m, y = map(int, args.start.split("-"))
    except ValueError:
        print("Invalid start format. Use MM-YYYY.")
        sys.exit(1)

    orchestrate_snapshots(args.file, args.hotel, m, y)

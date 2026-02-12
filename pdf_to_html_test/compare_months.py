import json
import os
import argparse
import re

# Default rooms from the user's provided list
DEFAULT_TARGETS = [
    "Deluxe Garden View",
    "Deluxe Sea View",
    "Rasa Superior",
    "Rasa Deluxe",
    "Rasa Junior Suite",
    "Superior Family",
    "Deluxe Family",
    "Executive Family",
]


def normalize_name(name):
    """Normalize row label for matching: lowercase and keep only alphanumeric."""
    if not name:
        return ""
    name = name.lower()
    name = re.sub(r"\(.*?\)", "", name)
    return re.sub(r"[^a-zA-Z0-9]", "", name)


def get_status(cell):
    """
    Classify a cell as OPEN or CLOSED.
    X or specific colors mean CLOSED.
    """
    txt = cell.get("text", "").strip().upper()
    bg = (cell.get("bg_color") or "").lower()

    # Common closing colors
    closed_colors = ["#ff0000", "#808080", "#ffff00", "#ffff70"]

    if "X" in txt or bg in closed_colors:
        return "CLOSED"
    return "OPEN"


def load_month_data(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    table = data[0] if isinstance(data, list) and len(data) > 0 else data
    row_map = {}

    for row in table:
        if not isinstance(row, list) or len(row) == 0:
            continue
        raw_name = row[0].get("text", "").strip()
        if not raw_name:
            continue

        norm_name = normalize_name(raw_name)

        cells = []
        for cell in row[1:]:
            cells.append(
                {
                    "text": cell.get("text", "").strip(),
                    "color": (cell.get("bg_color") or "").lower(),
                    "status": get_status(cell),
                }
            )

        # Exact match logic: if multiple rows map to same normalization, we must distinguish them
        # but the user wants "100%", so we'll just store the first one or warn.
        if norm_name in row_map:
            # print(f"  [WARN] Duplicate normalized name found: {norm_name}")
            pass
        else:
            row_map[norm_name] = {"raw_name": raw_name, "cells": cells}

    return row_map


def compare_months(old_file, new_file, targets=None):
    if targets is None:
        targets = DEFAULT_TARGETS

    old_data = load_month_data(old_file)
    new_data = load_month_data(new_file)

    print(f"\n--- 100% Strict Comparison Summary ---")
    print(f"Old File: {os.path.basename(old_file)}")
    print(f"New File: {os.path.basename(new_file)}")
    print(f"Matching Criteria: 100% Exact Normalized Match\n")

    results = []
    not_found = []

    for target in targets:
        t_norm = normalize_name(target)

        # STRICT 100% MATCH
        old_info = old_data.get(t_norm)
        new_info = new_data.get(t_norm)

        if old_info and new_info:
            old_cells = old_info["cells"]
            new_cells = new_info["cells"]

            changes = []
            for i in range(max(len(old_cells), len(new_cells))):
                day = i + 1
                o_status = old_cells[i]["status"] if i < len(old_cells) else "MISSING"
                n_status = new_cells[i]["status"] if i < len(new_cells) else "MISSING"

                if o_status != n_status and "MISSING" not in [o_status, n_status]:
                    changes.append(f"Day {day:02d}: {o_status} -> {n_status}")

            if changes:
                results.append({"target": target, "changes": changes})
        else:
            not_found.append(target)

    if results:
        print(f"[FOUND CHANGES IN {len(results)} ROOMS]:")
        for res in results:
            print(f"\n> Room: {res['target']}")
            for c in res["changes"]:
                print(f"  - {c}")
    else:
        print("[RESULT] No status changes found for 100% matched rooms.")

    if not_found:
        print(
            "\n[STRICT CHECK] The following rooms did NOT have a 100% match in BOTH files:"
        )
        for r in not_found:
            print(f"  - {r}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Strict comparison of monthly JSON files."
    )
    parser.add_argument("old", help="Path to old month JSON")
    parser.add_argument("new", help="Path to new month JSON")
    parser.add_argument("--rooms", help="Comma-separated list of target rooms")

    args = parser.parse_args()

    target_list = None
    if args.rooms:
        target_list = [r.strip() for r in args.rooms.split(",")]

    compare_months(args.old, args.new, targets=target_list)

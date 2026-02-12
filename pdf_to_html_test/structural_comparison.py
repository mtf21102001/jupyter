import json
import os
import sys


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def compare_cells(cell1, cell2):
    differences = {}

    t1 = cell1.get("text", "")
    t2 = cell2.get("text", "")
    if t1 != t2:
        differences["text"] = {"old": t1, "new": t2}

    b1 = cell1.get("bg_color")
    b2 = cell2.get("bg_color")
    if b1 != b2:
        differences["bg_color"] = {"old": b1, "new": b2}

    return differences


def compare_grids(old, new):
    report = []
    max_pages = max(len(old), len(new))

    for p in range(max_pages):
        if p >= len(old):
            report.append({"page": p, "issue": "Page missing in old file"})
            continue
        if p >= len(new):
            report.append({"page": p, "issue": "Page missing in new file"})
            continue

        old_tables = old[p]
        new_tables = new[p]
        max_tables = max(len(old_tables), len(new_tables))

        for t in range(max_tables):
            if t >= len(old_tables):
                report.append(
                    {"page": p, "table": t, "issue": "Table missing in old file"}
                )
                continue
            if t >= len(new_tables):
                report.append(
                    {
                        "page": p,
                        "table": t,
                        "row": r,
                        "issue": "Table missing in new file",
                    }
                )
                continue

            old_rows = old_tables[t]
            new_rows = new_tables[t]
            max_rows = max(len(old_rows), len(new_rows))

            for r in range(max_rows):
                if r >= len(old_rows):
                    report.append(
                        {
                            "page": p,
                            "table": t,
                            "row": r,
                            "issue": "Row missing in old file",
                        }
                    )
                    continue
                if r >= len(new_rows):
                    report.append(
                        {
                            "page": p,
                            "table": t,
                            "row": r,
                            "issue": "Row missing in new file",
                        }
                    )
                    continue

                old_cells = old_rows[r]
                new_cells = new_rows[r]
                max_cols = max(len(old_cells), len(new_cells))

                for c in range(max_cols):
                    if c >= len(old_cells):
                        report.append(
                            {
                                "page": p,
                                "table": t,
                                "row": r,
                                "col": c,
                                "issue": "Cell missing in old file",
                            }
                        )
                        continue
                    if c >= len(new_cells):
                        report.append(
                            {
                                "page": p,
                                "table": t,
                                "row": r,
                                "col": c,
                                "issue": "Cell missing in new file",
                            }
                        )
                        continue

                    diff = compare_cells(old_cells[c], new_cells[c])
                    if diff:
                        # Optional: filter out noise (like empty cell bg changes if irrelevant)
                        report.append(
                            {
                                "page": p,
                                "table": t,
                                "row": r,
                                "col": c,
                                "cell_text": old_cells[0].get("text")
                                if old_cells
                                else "",  # Context
                                "diff": diff,
                            }
                        )
    return report


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python structural_comparison.py <old_file> <new_file>")
        sys.exit(1)

    f_old = sys.argv[1]
    f_new = sys.argv[2]

    print(f"Loading {f_old}...")
    old_data = load_json(f_old)
    print(f"Loading {f_new}...")
    new_data = load_json(f_new)

    print("Comparing...")
    differences = compare_grids(old_data, new_data)

    output_path = "structural_diff_report.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(differences, f, indent=4, ensure_ascii=False)

    print(f"✅ Comparison done. Found {len(differences)} differences.")
    print(f"Summary written to {output_path}")

    # Print first few diffs
    if differences:
        print("\nFirst 5 differences:")
        for d in differences[:5]:
            print(json.dumps(d, indent=2))

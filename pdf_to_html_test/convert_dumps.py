import ast
import json
import os

files = ["raw_data_dump7.json", "raw_data_dump8.json"]


def convert_file(filename):
    if not os.path.exists(filename):
        print(f"File not found: {filename}")
        return

    print(f"Reading {filename}...")
    with open(filename, "r", encoding="utf-8") as f:
        content = f.read()

    # Extract the list part if it has python variable assignment
    if "pages_data =" in content:
        _, data_str = content.split("pages_data =", 1)
        data_str = data_str.strip()
    else:
        idx = content.find("[")
        if idx != -1:
            data_str = content[idx:]
        else:
            print(f"Could not find data in {filename}")
            return

    try:
        data = ast.literal_eval(data_str)
        print(f"Parsed {filename} successfully. Writing JSON...")

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        print(f"Converted {filename} to valid JSON.")
    except Exception as e:
        print(f"Failed to parse {filename}: {e}")


if __name__ == "__main__":
    for f in files:
        convert_file(f)

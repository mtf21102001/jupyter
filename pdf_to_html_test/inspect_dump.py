import json
import re
from collections import Counter


def normalize_text(text):
    """Standardizes text for comparison (removes extra spaces, correct common typos)."""
    if not text:
        return ""
    text = text.replace("Rom", "Room").replace("  ", " ").strip()
    return text


def build_master_template(data_dump):
    """
    Analyzes the entire dataset to build a 'Master Room Template'.
    It looks for the most frequent room names at each position.
    """
    # 1. Group by Month (conceptually, though dump is flat list of objects)
    # The dump is a list of [ {room:..., data:...}, ... ]
    # We need to identifying splits.
    # Actually, the dump from universal_comparison isn't segmented by month.
    # We need to rely on the 'Dates' in the data keys to segment.

    # Structure of dump is: [ {Key: (Room, Date), Value: {...}}, ... ]
    # Wait, the dump is a LIST of these? JSON dump format?
    # Let's inspect raw_data_dump.json structure first.
    pass


def run_normalization():
    # Load data
    try:
        with open("raw_data_dump.json", "r", encoding="utf-8") as f:
            raw_data = json.load(f)
    except FileNotFoundError:
        print("Error: raw_data_dump.json not found.")
        return

    # Since the raw dump structure might be complex, let's look at it.
    # It seems to be a list of items.
    # We need to group them by 'Month' to establish "Rows".

    # ... (Implementation depends on dump structure)
    print("Pending inspection of dump structure...")


if __name__ == "__main__":
    # First, let's just inspect the json structure to be sure
    with open("raw_data_dump.json", "r", encoding="utf-8") as f:
        data = json.load(f)
        print(f"Type: {type(data)}")
        if isinstance(data, list):
            print(f"Length: {len(data)}")
            if len(data) > 0:
                print(f"Sample: {data[0]}")
        elif isinstance(data, dict):
            print(f"Keys: {list(data.keys())[:5]}")
            first_val = next(iter(data.values()))
            print(f"Sample Val: {first_val}")

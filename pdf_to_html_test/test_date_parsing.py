import re
from datetime import datetime


def parse_dates(text):
    """
    Parses dates like '01-Feb' into ['2026-02-01'].
    Handles merged dates like '01-Aug 02-Aug' -> ['2026-08-01', '2026-08-02'].
    Assumes year 2026.
    """
    if not text:
        return []
    text = text.strip()

    # Regex to find all DD-Mon patterns
    matches = re.findall(r"(\d{1,2})-([A-Za-z]{3})", text)
    valid_dates = []

    for day, mon_str in matches:
        try:
            dt = datetime.strptime(f"{day}-{mon_str}-2026", "%d-%b-%Y")
            valid_dates.append(dt.strftime("%Y-%m-%d"))
        except ValueError:
            pass

    return valid_dates


# Test Cases
cases = ["01-Feb", "01-Aug 02-Aug", "31-Oct", "Invalid", "15-Dec 16-Dec 17-Dec"]

print("--- Testing Date Parsing Logic ---")
for c in cases:
    res = parse_dates(c)
    print(f"Input: '{c}' -> Output: {res}")

if "2026-08-01" in parse_dates("01-Aug 02-Aug") and "2026-08-02" in parse_dates(
    "01-Aug 02-Aug"
):
    print("\nSUCCESS: Merged dates parsed correctly!")
else:
    print("\nFAILURE: Merged dates logic failed.")

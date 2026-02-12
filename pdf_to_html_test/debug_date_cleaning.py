import re
from datetime import datetime


def parse_date(date_str, default_year="2026"):
    """Parses DD-Mon format (e.g., '01-Jan', 'Thu01-Jan') to YYYY-MM-DD."""
    try:
        # Regex to find "DD-Mon" regardless of prefix (like "Thu01-Jan")
        match = re.search(
            r"(\d{1,2})-(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)",
            date_str,
            re.IGNORECASE,
        )
        if not match:
            return None

        day, month = match.groups()
        if len(day) == 1:
            day = "0" + day

        # Title case month for strptime (Jan, Feb...)
        month = month.capitalize()

        dt = datetime.strptime(f"{day}-{month}-{default_year}", "%d-%b-%Y")
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        return None


test_cases = ["15-Nov", "Nov-15", "29-Jan", "Thu01-Jan", "RandomText", "15-Nov\n"]

print("Testing parse_date function...")
for tc in test_cases:
    res = parse_date(tc)
    print(f"'{tc}' -> {res}")

status_text = "15-Nov"
match = parse_date(status_text)
if match:
    print(f"\n[SUCCESS] '15-Nov' was parsed as {match}. The logic SHOULD clear it.")
else:
    print(f"\n[FAILURE] '15-Nov' was NOT parsed!")

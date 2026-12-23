"""Input and display helpers. Pressing Enter keeps the old value, if any."""
import re
from data import crops, LIMIT


def ask_text(label, default=None):
    hint = f" [{default}]" if default is not None else ""
    while True:
        text = input(f"{label}{hint}: ").strip()
        if text:
            return text
        if default is not None:
            return default
        print("This cannot be empty.")


def ask_number(label, default=None, positive=False):
    while True:
        try:
            number = float(ask_text(label, default))
        except ValueError:
            print("Enter a valid number.")
            continue
        # also rejects "nan" and "inf", which float() accepts
        if 0 <= number <= LIMIT and (number > 0 or not positive):
            return number
        low = "above 0" if positive else "0 or more"
        print(f"Enter a number that is {low} and at most {LIMIT:,}.")


def ask_choice(label, choices, default=None):
    while True:
        value = ask_text(f"{label} ({'/'.join(choices)})", default).title()
        if value in choices:
            return value
        print("Invalid choice.")


def valid_date(text):
    """Check a DD-MM-YYYY date, including month lengths.

    >>> valid_date("29-02-2028"), valid_date("31-02-2026")
    (True, False)
    """
    match = re.fullmatch(r"(\d{2})-(\d{2})-(\d{4})", text)
    if not match:
        return False
    day, month, year = map(int, match.groups())
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    days = [31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    return year >= 1 and 1 <= month <= 12 and 1 <= day <= days[month - 1]


def ask_date(default=None):
    while True:
        date = ask_text("Date (DD-MM-YYYY)", default)
        if valid_date(date):
            return date
        print("Enter a real date as DD-MM-YYYY.")


def ask_crop():
    """Return the chosen Crop ID, or None if it does not exist."""
    crop_id = ask_text("Crop ID").upper()
    if crop_id in crops:
        return crop_id
    print("Crop not found.")
    return None


def show(value):
    return "-" if value is None else f"{value:,.2f}"


def table(headers, rows):
    if not rows:
        print("No records.")
        return
    cells = [headers] + [[str(x) for x in row] for row in rows]
    widths = [max(map(len, column)) for column in zip(*cells)]
    for row in cells:
        print("  ".join(x.ljust(w) for x, w in zip(row, widths)))

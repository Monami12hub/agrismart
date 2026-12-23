"""Part D: Reports and Data Management."""
import csv
import json
from data import crops, expenses, SEASONS, CATEGORIES, LIMIT
from utils import valid_date, show
from part_b_expenses import total_expense
from part_c_analytics import total_production, profit

CROP_FILE = "crops.csv"
EXPENSE_FILE = "expenses.json"
REPORT_FILE = "report.txt"
FIELDS = ["crop_id", "name", "season", "area", "expected", "actual", "price"]
load_failed = False       # while True, saving is blocked to protect the files


def require(condition, message):
    if not condition:
        raise ValueError(message)


def valid_number(x, positive=False):
    return type(x) in (int, float) and 0 <= x <= LIMIT and (x > 0 or not positive)


def filled(x):
    return isinstance(x, str) and x.strip() != ""


def check_writable():
    require(not load_failed,
            "Not saved: fix the damaged file, then choose Load (changes since then are only in memory).")


def safe_write(path, write_content, empty):
    """Keep the old contents in path.bak and put them back if writing fails.
    write_content is a callback that writes the new data to an open file.
    """
    try:
        with open(path, "rb") as f:
            old = f.read()
        with open(path + ".bak", "wb") as f:      # if this fails, path is untouched
            f.write(old)
    except FileNotFoundError:
        old = empty                               # first save
    try:
        with open(path, "w", newline="", encoding="utf-8") as f:
            write_content(f)
    except BaseException:                         # includes Ctrl+C
        try:
            with open(path, "wb") as f:
                f.write(old)
        except OSError:
            print("Could not restore", path, "- the last good copy is in", path + ".bak")
        raise                                     # still report the original error


def save_crops():                                 # D1
    check_writable()

    def write(f):
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for cid, c in crops.items():
            writer.writerow({"crop_id": cid, **c})    # None is saved as blank

    safe_write(CROP_FILE, write, (",".join(FIELDS) + "\n").encode())


def save_expenses():                              # D2
    check_writable()
    safe_write(EXPENSE_FILE, lambda f: json.dump(expenses, f, indent=4), b"[]")


def read_bytes(path, empty):
    try:
        with open(path, "rb") as f:
            return f.read()
    except FileNotFoundError:
        return empty


def save_all():
    """Save both files together: if either fails, both go back as they were,
    so the two files never disagree about which crops exist.
    """
    check_writable()
    before = {CROP_FILE: read_bytes(CROP_FILE, (",".join(FIELDS) + "\n").encode()),
              EXPENSE_FILE: read_bytes(EXPENSE_FILE, b"[]")}
    try:
        save_expenses()     # first, so a deleted crop's expenses go before the crop
        save_crops()
    except BaseException:
        for path, old in before.items():
            try:
                if read_bytes(path, old) != old:
                    with open(path, "wb") as f:
                        f.write(old)
            except OSError:
                print("Could not restore", path, "- see", path + ".bak")
        raise


def read_crops():
    found = {}
    try:
        with open(CROP_FILE, newline="", encoding="utf-8-sig") as f:   # accepts Excel's BOM
            reader = csv.DictReader(f)
            require(reader.fieldnames == FIELDS, f"{CROP_FILE}: wrong column headings")
            for line, row in enumerate(reader, 2):
                where = f"{CROP_FILE} line {line}"
                require(None not in row and None not in row.values(),
                        f"{where}: wrong number of values")
                cid = row.pop("crop_id").strip().upper()     # accepts hand-typed c1
                require(filled(cid) and cid not in found, f"{where}: blank or repeated ID")
                try:
                    for key in ("area", "expected", "price"):
                        row[key] = float(row[key])
                    row["actual"] = float(row["actual"]) if row["actual"] else None
                except ValueError:
                    raise ValueError(f"{where}: a number is invalid")
                require(filled(row["name"]) and row["season"] in SEASONS,
                        f"{where}: bad name or season")
                require(valid_number(row["area"], True) and valid_number(row["expected"])
                        and valid_number(row["price"]) and
                        (row["actual"] is None or valid_number(row["actual"])),
                        f"{where}: a number is out of range")
                found[cid] = row
    except FileNotFoundError:
        print("No saved crops yet.")
    return found


def read_expenses(known_crops):
    try:
        with open(EXPENSE_FILE, encoding="utf-8-sig") as f:
            records = json.load(f)
    except FileNotFoundError:
        print("No saved expenses yet.")
        return []
    require(isinstance(records, list), f"{EXPENSE_FILE}: must contain a list")
    numbers = set()
    for position, e in enumerate(records, 1):
        where = f"{EXPENSE_FILE} record {position}"
        require(isinstance(e, dict), f"{where}: not a record")
        number = e.get("expense_id")
        require(type(number) is int and number > 0 and number not in numbers,
                f"{where}: bad or repeated expense_id")
        numbers.add(number)
        if filled(e.get("crop_id")):
            e["crop_id"] = e["crop_id"].strip().upper()
        require(e.get("crop_id") in known_crops if filled(e.get("crop_id")) else False,
                f"{where}: unknown crop_id")
        require(e.get("category") in CATEGORIES, f"{where}: bad category")
        require(isinstance(e.get("date"), str) and valid_date(e["date"]), f"{where}: bad date")
        require(valid_number(e.get("amount"), True), f"{where}: missing or bad amount")
        if e["category"] == "Fertilizer":
            require(filled(e.get("fertilizer")) and valid_number(e.get("quantity_kg"), True),
                    f"{where}: missing fertilizer name or quantity")
    return records


def load_all():                                   # D3
    """Check both files completely before replacing the data in memory."""
    global load_failed
    load_failed = True
    try:
        new_crops = read_crops()
        new_expenses = read_expenses(new_crops)
    except RecursionError:
        raise ValueError(f"{EXPENSE_FILE}: damaged (nested too deeply)")
    except csv.Error as error:
        raise ValueError(f"{CROP_FILE}: {error}")
    load_failed = False
    crops.clear()
    crops.update(new_crops)
    expenses[:] = new_expenses                    # replace, never duplicate


def profit_loss_lines():
    lines = []
    for cid, c in crops.items():
        fert = sum(e.get("quantity_kg", 0) for e in expenses if e["crop_id"] == cid)
        text = f"{c['name']} ({cid}): Expense Rs {total_expense(cid):,.2f}, Fertilizer {show(fert)} kg, "
        if c["actual"] is None:
            text += "NOT HARVESTED"
        else:
            amount = profit(cid)
            status = "PROFIT" if amount > 0 else "LOSS" if amount < 0 else "BREAK-EVEN"
            text += f"Income Rs {c['actual'] * c['price']:,.2f}, {status} Rs {abs(amount):,.2f}"
        lines.append(text)
    return lines


def show_profit_loss():                           # D4
    print("\n".join(profit_loss_lines()) or "No crops.")


def generate_report():                            # D5
    income = sum(c["actual"] * c["price"] for c in crops.values()
                 if c["actual"] is not None)
    lines = [
        "===== AGRISMART REPORT =====",
        f"Total crops: {len(crops)}",
        f"Total production: {total_production():.2f} quintals",
        f"Total expenses: Rs {total_expense():,.2f}",
        f"Total income: Rs {income:,.2f}",
        f"Net cash position (includes unharvested crops' costs): Rs {income - total_expense():,.2f}",
        "",
        "Crop-wise profit and loss:"
    ] + profit_loss_lines()
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print("\nReport saved to", REPORT_FILE)

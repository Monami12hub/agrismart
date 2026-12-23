"""Part B: Agricultural Expense Management."""
from data import crops, expenses, CATEGORIES
from utils import ask_text, ask_number, ask_choice, ask_date, ask_crop, show, table


def total_expense(crop_id=None):
    """Total for one crop, or for all crops if no ID is given."""
    # rounded to paise, so equal totals compare as equal
    return round(sum(e["amount"] for e in expenses
                     if crop_id is None or e["crop_id"] == crop_id), 2)


def fill_expense(expense, old=None):
    old = old or {}
    expense["category"] = ask_choice("Category", CATEGORIES, old.get("category"))
    expense["date"] = ask_date(old.get("date"))
    expense["amount"] = ask_number("Amount (Rs)", old.get("amount"), positive=True)
    if expense["category"] == "Fertilizer":
        expense["fertilizer"] = ask_text("Fertilizer name", old.get("fertilizer"))
        expense["quantity_kg"] = ask_number("Quantity (kg)", old.get("quantity_kg"),
                                            positive=True)
    else:
        expense.pop("fertilizer", None)
        expense.pop("quantity_kg", None)


def add_expense():                                # B1, B2
    crop_id = ask_crop()
    if not crop_id:
        return
    next_id = max((e["expense_id"] for e in expenses), default=0) + 1
    expense = {"expense_id": next_id, "crop_id": crop_id}
    fill_expense(expense)
    expenses.append(expense)
    print(f"Expense #{next_id} recorded.")


def list_expenses():                              # B2
    table(["No.", "Crop", "Category", "Date", "Amount", "Fertilizer", "Kg"],
          [[e["expense_id"], e["crop_id"], e["category"], e["date"],
            show(e["amount"]), e.get("fertilizer", "-"), show(e.get("quantity_kg"))]
           for e in expenses])


def update_expense():                             # B4
    list_expenses()
    if not expenses:
        return
    number = ask_number("Expense number to update")
    for expense in expenses:
        if expense["expense_id"] == number:
            changed = dict(expense)
            fill_expense(changed, expense)
            expense.clear()
            expense.update(changed)
            print("Expense updated.")
            return
    print("Expense not found.")


def crop_costs():                                 # B3, B5, B6
    rows = []
    for cid in sorted(crops, key=total_expense, reverse=True):
        crop, total = crops[cid], total_expense(cid)
        estimated = crop["actual"] is None
        units = crop["expected"] if estimated else crop["actual"]
        rows.append([cid, crop["name"], show(total),
                     show(total / units if units else None),
                     "estimated" if estimated else "actual"])
    table(["ID", "Name", "Total expense", "Cost/qtl", "Yield basis"], rows)
    highest = max(map(total_expense, crops), default=0)
    if highest > 0:
        names = [c["name"] for i, c in crops.items() if total_expense(i) == highest]
        print(f"\nHighest expense: {', '.join(names)} (Rs {highest:,.2f})")


def fertilizer_usage():
    usage = {}
    names = {}                      # keeps the spelling first typed, e.g. NPK
    for e in expenses:
        if e["category"] == "Fertilizer":
            name = names.setdefault(e["fertilizer"].lower(), e["fertilizer"])
            key = (e["crop_id"], name)
            kg, cost = usage.get(key, (0, 0))
            usage[key] = (kg + e["quantity_kg"], cost + e["amount"])
    table(["Crop", "Fertilizer", "Total kg", "Kg/acre", "Cost"],
          [[cid, name, show(kg), show(kg / crops[cid]["area"]), show(cost)]
           for (cid, name), (kg, cost) in usage.items() if cid in crops])

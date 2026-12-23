"""Shared test helpers (work with pytest or with run_tests.py)."""
import builtins, io, tempfile
from contextlib import redirect_stdout
from data import crops, expenses
import part_d_reports as d


def reset():
    crops.clear()
    expenses.clear()
    d.load_failed = False
    folder = tempfile.mkdtemp()       # never touches your real data files
    d.CROP_FILE = folder + "/crops.csv"
    d.EXPENSE_FILE = folder + "/expenses.json"
    d.REPORT_FILE = folder + "/report.txt"


def crop(cid="C1", name="Rice", season="Kharif", area=2.0, expected=40.0,
         actual=45.0, price=2000.0):
    crops[cid] = dict(name=name, season=season, area=area, expected=expected,
                      actual=actual, price=price)


def expense(amount=500.0, cid="C1", category="Seeds", **extra):
    expenses.append(dict(expense_id=len(expenses) + 1, crop_id=cid, category=category,
                         date="01-06-2026", amount=amount, **extra))


def run(function, *keys):
    """Call function, typing keys at its prompts. Returns what it printed."""
    answers, old, out = iter(keys), builtins.input, io.StringIO()
    builtins.input = lambda prompt="": next(answers)
    try:
        with redirect_stdout(out):
            function()
    finally:
        builtins.input = old
    return out.getvalue()

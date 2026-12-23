"""AgriSmart website - run this file, then open http://127.0.0.1:5000"""
import io
from contextlib import redirect_stdout
from flask import Flask, render_template, request, redirect, flash, send_file

import part_a_crops as a
import part_b_expenses as b
import part_c_analytics as c
import part_d_reports as d
from data import crops, expenses, SEASONS, CATEGORIES

app = Flask(__name__)
app.secret_key = "agrismart-local"      # needed for flash messages


def text_of(function):
    """Run a console function and return what it prints."""
    out = io.StringIO()
    with redirect_stdout(out):
        function()
    return out.getvalue()


def number(field, positive=False):
    value = float(request.form[field] or 0)
    if not d.valid_number(value, positive):
        raise ValueError(f"{field} must be {'above 0' if positive else '0 or more'}")
    return value


def save(message):
    d.save_all()
    flash(message)


@app.route("/")
def home():
    key = request.args.get("search", "")
    edit = request.args.get("edit", "")
    return render_template("index.html", page="crops", crops=crops, key=key,
                           ids=a.find_crops(key) if key else list(crops),
                           groups=a.season_groups(), seasons=SEASONS,
                           edit=edit if edit in crops else "")


@app.post("/crop")
def save_crop():
    f = request.form
    crop_id, name = f["id"].strip().upper(), f["name"].strip().title()
    try:
        if not crop_id or not name or f["season"] not in SEASONS:
            raise ValueError("ID, name and season are required")
        if f["mode"] == "add" and crop_id in crops:
            raise ValueError("This Crop ID already exists")
        harvested = f["actual"] != ""
        crops[crop_id] = {
            "name": name, "season": f["season"],
            "area": number("area", True), "expected": number("expected"),
            "actual": number("actual") if harvested else None,
            "price": number("price", True) if harvested else 0.0}
        save("Crop saved.")
    except (ValueError, OSError) as error:
        flash(f"Not saved: {error}")
    return redirect("/")


@app.post("/crop/delete/<crop_id>")
def delete_crop(crop_id):
    if crop_id in crops:
        a.remove_crop(crop_id)
        save("Crop deleted.")
    return redirect("/")


@app.route("/expenses")
def expense_page():
    edit = request.args.get("edit", type=int)
    old = next((e for e in expenses if e["expense_id"] == edit), {})
    return render_template("index.html", page="expenses", crops=crops, old=old,
                           expenses=expenses, categories=CATEGORIES,
                           costs=text_of(b.crop_costs),
                           fertilizer=text_of(b.fertilizer_usage))


@app.post("/expense")
def save_expense():
    f = request.form
    try:
        day = "-".join(reversed(f["date"].split("-")))      # to DD-MM-YYYY
        if f["crop_id"] not in crops or f["category"] not in CATEGORIES \
                or not d.valid_date(day):
            raise ValueError("choose a crop, category and date")
        item = {"crop_id": f["crop_id"], "category": f["category"],
                "date": day, "amount": number("amount", True)}
        if item["category"] == "Fertilizer":
            if not f["fertilizer"].strip():
                raise ValueError("enter the fertilizer name")
            item["fertilizer"] = f["fertilizer"].strip()
            item["quantity_kg"] = number("quantity_kg", True)
        old = next((e for e in expenses if str(e["expense_id"]) == f["expense_id"]), None)
        if old:
            item["expense_id"] = old["expense_id"]
            expenses[expenses.index(old)] = item
        else:
            item["expense_id"] = max((e["expense_id"] for e in expenses), default=0) + 1
            expenses.append(item)
        save("Expense saved.")
    except (ValueError, OSError) as error:
        flash(f"Not saved: {error}")
    return redirect("/expenses")


@app.route("/analytics")
def analytics():
    parts = [("Top 3 crops", c.top_3_crops), ("Total expenses", c.show_total_expense),
             ("Most profitable crop", c.most_profitable), ("Average yield", c.average_yield),
             ("Season-wise production", c.season_production),
             ("Expected vs actual yield", c.compare_yield)]
    return render_template("index.html", page="analytics",
                           results=[(title, text_of(fn)) for title, fn in parts])


@app.route("/reports")
def reports():
    text_of(d.generate_report)                  # writes report.txt
    with open(d.REPORT_FILE, encoding="utf-8") as f:
        return render_template("index.html", page="reports", report=f.read())


@app.route("/download/<kind>")
def download(kind):
    files = {"crops": d.CROP_FILE, "expenses": d.EXPENSE_FILE, "report": d.REPORT_FILE}
    d.save_all()
    text_of(d.generate_report)
    import os
    return send_file(os.path.abspath(files.get(kind, d.REPORT_FILE)), as_attachment=True)


@app.post("/load")
def load():
    try:
        d.load_all()
        flash("Saved data loaded.")
    except (ValueError, OSError) as error:
        flash(f"Could not load: {error}")
    return redirect("/reports")


if __name__ == "__main__":
    d.load_all()
    app.run()

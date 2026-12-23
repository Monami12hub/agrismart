"""Part A: Crop Management."""
from data import crops, expenses, SEASONS
from utils import ask_text, ask_number, ask_choice, ask_crop, show


# ---- logic (used by both the console menu and the website) ----
def find_crops(key):                  # search by ID or name
    key = key.strip().lower()
    return [i for i in crops
            if key in (i.lower(), crops[i]["name"].lower())]


def remove_crop(crop_id):             # delete a crop and its expenses
    del crops[crop_id]
    expenses[:] = [e for e in expenses if e["crop_id"] != crop_id]


def season_groups():                  # {season: [crop IDs]}
    return {s: [i for i in crops if crops[i]["season"] == s] for s in SEASONS}


# ---- console menu ----
def show_crop(crop_id):
    c = crops[crop_id]
    print(f"ID: {crop_id} | Name: {c['name']} | Season: {c['season']} | "
          f"Area: {c['area']} acres | Expected: {c['expected']} | "
          f"Actual: {show(c['actual'])} | Price: {c['price']}")


def read_details(old=None):
    old = old or {}
    crop = {
        "name": ask_text("Crop name", old.get("name")).title(),
        "season": ask_choice("Season", SEASONS, old.get("season")),
        "area": ask_number("Land area (acres)", old.get("area"), positive=True),
        "expected": ask_number("Expected yield (quintals)", old.get("expected")),
        "actual": None,
        "price": 0.0
    }
    if ask_choice("Harvested?", ("Yes", "No")) == "Yes":
        crop["actual"] = ask_number("Actual yield (quintals)", old.get("actual"))
        crop["price"] = ask_number("Price per quintal", old.get("price") or None,
                                   positive=True)
    return crop


def add_crop():
    crop_id = ask_text("Crop ID").upper()
    if crop_id in crops:
        print("This ID already exists.")
        return
    crops[crop_id] = read_details()
    print("Crop added.")


def display_crops():
    if not crops:
        print("No crops registered.")
    for crop_id in crops:
        show_crop(crop_id)


def search_crop():
    found = find_crops(ask_text("Enter Crop ID or Name"))
    if not found:
        print("Crop not found.")
    for crop_id in found:
        show_crop(crop_id)


def update_crop():
    crop_id = ask_crop()
    if crop_id:
        crops[crop_id] = read_details(crops[crop_id])
        print("Crop updated.")


def delete_crop():
    crop_id = ask_crop()
    if crop_id:
        remove_crop(crop_id)
        print("Crop deleted.")


def season_wise_crops():
    for season, ids in season_groups().items():
        print(f"\n--- {season} ---")
        for crop_id in ids:
            show_crop(crop_id)

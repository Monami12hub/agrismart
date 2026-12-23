"""Part C: Agricultural Analytics."""
from data import crops, SEASONS
from part_b_expenses import total_expense


def harvested():
    return {i: c for i, c in crops.items() if c["actual"] is not None}


def total_production():
    return sum(c["actual"] for c in harvested().values())


def profit(crop_id):
    crop = crops[crop_id]
    # rounded to paise, so 0.1 + 0.2 against 0.3 is break-even
    return round(crop["actual"] * crop["price"] - total_expense(crop_id), 2)


def top_3_crops():                                # C1
    ranked = sorted(harvested().values(), key=lambda c: c["actual"], reverse=True)
    if not ranked:
        print("No harvest data.")
    for crop in ranked:
        # tied crops share a rank, so a tie for 3rd place is not cut off
        rank = 1 + len([c for c in ranked if c["actual"] > crop["actual"]])
        if rank <= 3:
            print(f"{rank}. {crop['name']} - {crop['actual']:.2f} quintals")


def show_total_expense():                         # C2
    print(f"Total agricultural expenses: Rs {total_expense():,.2f}")


def most_profitable():                            # C3
    data = harvested()
    if not data:
        print("No harvest data.")
        return
    best = max(map(profit, data))
    names = [f"{c['name']} ({i})" for i, c in data.items() if profit(i) == best]
    label = "Most profitable" if best > 0 else "No crop made a profit. Best"
    print(f"{label}: {', '.join(names)}, Rs {best:,.2f}")


def average_yield():                              # C4
    data = harvested().values()
    if not data:
        print("No harvest data.")
        return
    print(f"Average per crop record: {total_production() / len(data):.2f} quintals")
    print(f"Average per acre: {total_production() / sum(c['area'] for c in data):.2f} quintals")


def season_production():                          # C5
    for season in SEASONS:
        amounts = [c["actual"] for c in harvested().values() if c["season"] == season]
        print(f"{season}: {len(amounts)} harvested, {sum(amounts):.2f} quintals")


def compare_yield():                              # C6
    if not harvested():
        print("No harvest data.")
    for crop in harvested().values():
        difference = crop["actual"] - crop["expected"]
        print(f"{crop['name']}: expected {crop['expected']:.2f}, "
              f"actual {crop['actual']:.2f}, difference {difference:+.2f}")

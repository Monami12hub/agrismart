"""AgriSmart - run this file."""
import part_a_crops as a
import part_b_expenses as b
import part_c_analytics as c
import part_d_reports as d

MENUS = {
    "1": ("A. Crop Management", [
        ("Add crop", a.add_crop), ("Display crops", a.display_crops),
        ("Search crop", a.search_crop), ("Update crop / record harvest", a.update_crop),
        ("Delete crop", a.delete_crop), ("Season-wise crops", a.season_wise_crops)]),
    "2": ("B. Expenses", [
        ("Add expense", b.add_expense), ("Show expenses", b.list_expenses),
        ("Update expense", b.update_expense),
        ("Totals, highest expense, cost per quintal", b.crop_costs),
        ("Fertilizer usage", b.fertilizer_usage)]),
    "3": ("C. Analytics", [
        ("Top 3 crops", c.top_3_crops), ("Total expenses", c.show_total_expense),
        ("Most profitable crop", c.most_profitable), ("Average yield", c.average_yield),
        ("Season-wise production", c.season_production),
        ("Expected vs actual yield", c.compare_yield)]),
    "4": ("D. Reports and Data", [
        ("Save crops (CSV)", d.save_all), ("Save expenses (JSON)", d.save_all),
        ("Load saved data", d.load_all), ("Profit/loss report", d.show_profit_loss),
        ("Text report", d.generate_report)])
}
CHANGES = (a.add_crop, a.update_crop, a.delete_crop, b.add_expense, b.update_expense)


def sub_menu(title, items):
    while True:
        print(f"\n--- {title} ---")
        for number, (label, _) in enumerate(items, 1):
            print(f"{number}. {label}")
        print("0. Back")
        choice = input("Choice: ").strip()
        if choice == "0":
            return
        if choice in [str(n) for n in range(1, len(items) + 1)]:
            action = items[int(choice) - 1][1]
            try:
                action()
                if action in CHANGES:
                    d.save_all()          # auto-save after every change
            except OSError as error:
                print("File error (is the file open in Excel?):", error)
                print("Your change is not on disk yet. Close the file, then save from menu D.")
            except ValueError as error:
                print("Error:", error)
        else:
            print("Invalid choice.")


def main():
    try:
        d.load_all()
    except (ValueError, OSError) as error:
        print("Saved data could not be read, so nothing was changed:", error)
        print("The previous save, if any, is in the file ending .bak")
        return
    try:
        while True:
            print("\n===== AgriSmart =====")
            for key, (title, _) in MENUS.items():
                print(f"{key}. {title}")
            print("0. Exit")
            choice = input("Choice: ").strip()
            if choice == "0":
                break
            if choice in MENUS:
                sub_menu(*MENUS[choice])
            else:
                print("Invalid choice.")
    except (KeyboardInterrupt, EOFError):
        print("\nClosing. Completed changes are already saved.")


if __name__ == "__main__":
    main()

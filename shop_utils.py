"""Functions for the menu, user input and the shop actions.

Name : rithithoshan thangavel, Student ID : GH1045659
"""

import shop_classes as sc


def display_menu():
    """Show the main menu."""
    print("\n*** iPHONE PARTS SHOP MENU ***")
    print("1. Check all stock and rates\n"
          "2. Check one part\n"
          "3. Sell a part\n"
          "4. Add new stock\n"
          "5. Change a rate\n"
          "6. Sales report\n"
          "7. End program\n")


def get_user_choice():
    """Return the menu choice as text."""
    return input("Please choose 1 to 7\n").strip()


def ask_whole_number(prompt):
    """Ask until the user types a whole number above zero."""
    while True:
        try:
            number = int(input(prompt))
            if number > 0:
                return number
            print("The number must be greater than zero.")
        except ValueError:
            print("Please type a whole number, for example 3.")


def ask_option(title, options):
    """Show numbered options and return the number chosen, from 0."""
    for number, option in enumerate(options, start=1):
        print(f"{number}. {option}")
    while True:
        number = ask_whole_number(f"Choose a {title} (1-{len(options)}): ")
        if number <= len(options):
            return number - 1
        print(f"There is no {title} with that number.")


def ask_part(inventory):
    """Ask for the iPhone model, then for one of its four parts."""
    model = sc.MODELS[ask_option("model", sc.MODELS)]
    parts = [part for part in inventory.get_all() if part.model == model]
    names = [part.name for part in parts]
    return parts[ask_option("part", names)]


def show_stock(inventory):
    """Show every part of both models, with rate and quantity."""
    for model in sc.MODELS:
        print(f"\n{model}:")
        for part in inventory.get_all():
            if part.model == model:
                warning = "  <-- LOW STOCK" if part.is_low() else ""
                print(f"{part}{warning}")
    print(f"Total stock value: EUR {inventory.total_value():.2f}")


def show_part(inventory):
    """Show one part chosen by the user."""
    print(ask_part(inventory))


def sell_part(inventory, sales_log):
    """Sell units of a part and save the new stock."""
    part = ask_part(inventory)
    print(part)
    amount = ask_whole_number("How many are sold? ")
    try:
        part.remove_stock(amount)
    except ValueError as error:
        print(f"Sale cancelled. {error}")
        return

    sale = sc.Sale(part.model, part.name, amount, part.rate)
    try:
        inventory.save()
        sales_log.record(sale)
    except OSError as error:
        part.add_stock(amount)    # undo the change in memory
        try:
            inventory.save()      # and in the file, if possible
        except OSError:
            print("Warning: please check stock.csv by hand.")
        print(f"Sale cancelled, the file could not be saved: {error}")
        return

    print(f"Sold! Total: EUR {sale.total():.2f}. "
          f"{part.name} left: {part.quantity}")


def add_new_stock(inventory):
    """Add delivered units to a part."""
    part = ask_part(inventory)
    amount = ask_whole_number("How many arrived? ")
    part.add_stock(amount)
    try:
        inventory.save()
        print(f"Saved. {part.name} in stock: {part.quantity}")
    except OSError as error:
        part.remove_stock(amount)
        print(f"Not saved: {error}")


def change_part_rate(inventory):
    """Change the selling rate of a part."""
    part = ask_part(inventory)
    old_rate = part.rate
    try:
        part.change_rate(float(input("New rate in EUR: ")))
        inventory.save()
        print(f"Saved. New rate: EUR {part.rate:.2f}")
    except ValueError:
        print("Not changed. Type a number greater than zero.")
    except OSError as error:
        part.change_rate(old_rate)
        print(f"Not saved: {error}")


def show_report(sales_log):
    """Show all sales and the totals."""
    try:
        sales = sales_log.read_all()
        if not sales:
            print("\nNo sales recorded yet.")
            return
        print("\nSales report:")
        for sale in sales:
            print(sale)
        print(f"Units sold: {sales_log.total_units()}")
        print(f"Money received: EUR {sales_log.total_revenue():.2f}")
    except (ValueError, OSError) as error:
        print(f"Could not read the sales report: {error}")

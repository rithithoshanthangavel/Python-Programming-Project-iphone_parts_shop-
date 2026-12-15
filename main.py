"""
iPHONE PARTS SHOP
Menu-driven stock system for shop employees, using modules and classes.

Name : rithithoshan thangavel, Student ID : GH1045659

(This is the main file that the  store stock manage associate will run.
It imports the modules with the necessary functions and classes.)
"""

import os

import shop_classes as sc
import shop_utils as su

# keep the data files in the same folder as this program
FOLDER = os.path.dirname(os.path.abspath(__file__))


def main():
    """Load the stock and run the menu until the user ends the program."""
    print("\nWelcome to the iPhone Parts Shop!")
    inventory = sc.Inventory(os.path.join(FOLDER, "stock.csv"))
    sales_log = sc.SalesLog(os.path.join(FOLDER, "sales.csv"))

    try:
        inventory.load()
    except (OSError, ValueError) as error:
        print(f"Cannot open the stock file: {error}")
        return

    play = True
    while play:
        su.display_menu()
        match su.get_user_choice():
            case "1":
                su.show_stock(inventory)
            case "2":
                su.show_part(inventory)
            case "3":
                su.sell_part(inventory, sales_log)
            case "4":
                su.add_new_stock(inventory)
            case "5":
                su.change_part_rate(inventory)
            case "6":
                su.show_report(sales_log)
            case "7":
                play = False
                print("\nStock is saved. Goodbye!")
            case _:
                print("Invalid choice. Please type a number from 1 to 7.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram closed.")

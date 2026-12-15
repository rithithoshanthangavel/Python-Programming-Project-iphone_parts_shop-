"""Tests for the classes, kept separate from main.py.

Run with: python test_shop.py
The tests use a temporary folder, so the real shop data is not changed.
"""

import os
import tempfile

import shop_classes as sc


def expect_error(error_type, action):
    """Fail unless running action() raises error_type."""
    try:
        action()
    except error_type:
        return
    raise AssertionError(f"{error_type.__name__} was not raised")


def main():
    """Run every test and print the results."""
    part = sc.SparePart("iPhone Duo", "display", "Display",
                        45.0, 20)

    part.remove_stock(5)
    assert part.quantity == 15
    print("PASS 1: selling 5 of 20 leaves 15")

    expect_error(ValueError, lambda: part.remove_stock(50))
    assert part.quantity == 15
    print("PASS 2: overselling is refused")

    expect_error(ValueError, lambda: part.remove_stock(-2))
    print("PASS 3: negative quantity is refused")

    expect_error(ValueError, lambda: part.change_rate(float("nan")))
    assert part.rate == 45.0
    print("PASS 4: invalid rate is refused")

    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "stock.csv")
        inventory = sc.Inventory(path)
        expect_error(FileNotFoundError, inventory.load)
        print("PASS 5: missing stock file is detected")

        for model in sc.MODELS:
            for code in sc.PART_CODES:
                inventory.parts[(model, code)] = sc.SparePart(
                    model, code, code, 10.0, 8)
        inventory.find_part("iPhone Duo", "battery").remove_stock(3)
        inventory.save()
        reloaded = sc.Inventory(path)
        reloaded.load()
        assert reloaded.find_part("iPhone Duo", "battery").quantity == 5
        other = reloaded.find_part("iPhone 18 Pro Max", "battery")
        assert other.quantity == 8
        print("PASS 6: stock is saved per model and loaded again")

        with open(path, "w", encoding="utf-8") as f:
            f.write("model,code,name,rate,quantity\n"
                    "iPhone Duo,display,Display,abc,2\n")
        expect_error(ValueError, reloaded.load)
        print("PASS 7: damaged stock file is detected")

        log = sc.SalesLog(os.path.join(folder, "sales.csv"))
        assert log.read_all() == []
        log.record(sc.Sale("iPhone Duo", "Display", 2, 45.0))
        assert log.total_units() == 2 and log.total_revenue() == 90.0
        print("PASS 8: sale is recorded and totalled")

    print("\nAll 8 tests passed.")


if __name__ == "__main__":
    main()

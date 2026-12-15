"""Classes for the iPhone spare parts wholesale shop.

Author: [your name], [your student ID]
"""

import csv      # for reading and writing the data files
import math     # for math.isfinite() to reject "nan" and "inf" rates
import os       # for replacing and checking files
from datetime import datetime   # to record the date and time of a sale

LOW_STOCK_LIMIT = 5
MODELS = ("iPhone 18 Pro Max", "iPhone Duo")
PART_CODES = ("display", "battery", "camera", "ccboard")
STOCK_FIELDS = ["model", "code", "name", "rate", "quantity"]
SALE_FIELDS = ["date_time", "model", "part", "quantity", "rate", "total"]


###########################################################################
class SparePart:
    """One type of spare part.

    Attributes: model:str, code:str, name:str, rate:float, quantity:int
    Methods: add_stock(), remove_stock(), change_rate(), stock_value(),
        is_low(), to_row()
    """

    def __init__(self, model, code, name, rate, quantity):
        if quantity < 0:
            raise ValueError("Stock cannot be negative.")
        self.model = model
        self.code = code
        self.name = name
        self.quantity = quantity
        self.change_rate(rate)

    def add_stock(self, amount):
        """Add newly delivered units to the stock."""
        if amount <= 0:
            raise ValueError("Quantity must be greater than zero.")
        self.quantity += amount

    def remove_stock(self, amount):
        """Remove sold units, never going below zero."""
        if amount <= 0:
            raise ValueError("Quantity must be greater than zero.")
        if amount > self.quantity:
            raise ValueError(f"Not enough stock. Only {self.quantity} left.")
        self.quantity -= amount

    def change_rate(self, rate):
        """Set a new selling rate for one unit."""
        if not math.isfinite(rate) or rate <= 0:
            raise ValueError("Rate must be a number greater than zero.")
        self.rate = round(rate, 2)

    def stock_value(self):
        """Return the value of all units of this part."""
        return self.rate * self.quantity

    def is_low(self):
        """Return True if this part should be reordered."""
        return self.quantity <= LOW_STOCK_LIMIT

    def to_row(self):
        """Return the part as a dictionary for the CSV file."""
        return {"model": self.model, "code": self.code,
                "name": self.name, "rate": f"{self.rate:.2f}",
                "quantity": self.quantity}

    def __str__(self):
        return (f"{self.name:<10} rate: EUR {self.rate:>8.2f}   "
                f"in stock: {self.quantity}")


###########################################################################
class Inventory:
    """All the spare parts in the shop, for both iPhone models.

    Attributes: path:str, parts:dict
    Methods: load(), save(), find_part(), get_all(), low_stock(),
        total_value()
    """

    def __init__(self, path):
        self.path = path
        self.parts = {}

    def load(self):
        """Read the stock file. Raise ValueError if it is damaged."""
        parts = {}
        with open(self.path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                try:
                    part = SparePart(row["model"], row["code"], row["name"],
                                     float(row["rate"]),
                                     int(row["quantity"]))
                except (KeyError, TypeError) as error:
                    raise ValueError("A column is missing.") from error
                parts[(part.model, part.code)] = part
        wanted = {(model, code) for model in MODELS for code in PART_CODES}
        if set(parts) != wanted:
            raise ValueError("The file must list four parts per model.")
        self.parts = parts

    def save(self):
        """Write the stock to a temporary file, then replace the old one."""
        temp_path = self.path + ".tmp"
        with open(temp_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=STOCK_FIELDS)
            writer.writeheader()
            for part in self.get_all():
                writer.writerow(part.to_row())
        os.replace(temp_path, self.path)

    def find_part(self, model, code):
        """Return one part of one model (KeyError if unknown)."""
        return self.parts[(model, code)]

    def get_all(self):
        """Return the parts in menu order."""
        return [self.parts[(model, code)]
                for model in MODELS for code in PART_CODES]

    def low_stock(self):
        """Return the parts that are running low."""
        return [part for part in self.get_all() if part.is_low()]

    def total_value(self):
        """Return the value of the whole stock."""
        return sum(part.stock_value() for part in self.get_all())


###########################################################################
class Sale:
    """One completed sale.

    Attributes: model:str, part_name:str, quantity:int, rate:float,
        date_time:str
    Methods: total(), to_row(), from_row(), __str__()
    """

    def __init__(self, model, part_name, quantity, rate, date_time=None):
        self.model = model
        self.part_name = part_name
        self.quantity = quantity
        self.rate = rate
        self.date_time = date_time or datetime.now().strftime(
            "%Y-%m-%d %H:%M")

    def total(self):
        """Return the money received for this sale."""
        return self.quantity * self.rate

    def to_row(self):
        """Return the sale as a dictionary for the CSV file."""
        return {"date_time": self.date_time, "model": self.model,
                "part": self.part_name,
                "quantity": self.quantity, "rate": f"{self.rate:.2f}",
                "total": f"{self.total():.2f}"}

    @classmethod
    def from_row(cls, row):
        """Create a Sale from one row of the CSV file."""
        return cls(row["model"], row["part"], int(row["quantity"]),
                   float(row["rate"]), row["date_time"])

    def __str__(self):
        return (f"{self.date_time}  {self.model}  {self.part_name:<9} "
                f"x {self.quantity} = EUR {self.total():.2f}")


###########################################################################
class SalesLog:
    """The history of sales, kept in a CSV file.

    Attributes: path:str
    Methods: record(), read_all(), total_units(), total_revenue()
    """

    def __init__(self, path):
        self.path = path

    def record(self, sale):
        """Add one sale to the end of the file."""
        new_file = (not os.path.exists(self.path)
                    or os.path.getsize(self.path) == 0)
        with open(self.path, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=SALE_FIELDS)
            if new_file:
                writer.writeheader()
            writer.writerow(sale.to_row())

    def read_all(self):
        """Return all sales. No file yet means no sales."""
        try:
            with open(self.path, newline="", encoding="utf-8") as f:
                return [Sale.from_row(row) for row in csv.DictReader(f)]
        except FileNotFoundError:
            return []
        except (KeyError, TypeError) as error:
            raise ValueError("The sales file is damaged.") from error

    def total_units(self):
        """Return the number of units sold."""
        return sum(sale.quantity for sale in self.read_all())

    def total_revenue(self):
        """Return the money received from all sales."""
        return sum(sale.total() for sale in self.read_all())

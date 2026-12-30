"""Loading and saving the expenses and budgets."""

import csv
import json
from decimal import Decimal
from pathlib import Path

DATA_FOLDER = Path(__file__).parent.parent / "data"
EXPENSES_PATH = DATA_FOLDER / "expenses.json"
BUDGETS_PATH = DATA_FOLDER / "budgets.json"
EXPORT_PATH = DATA_FOLDER / "expenses.csv"
BACKUP_PATH = DATA_FOLDER / "expenses-backup.json"


def load_expenses() -> list[dict]:
    """Return the saved expenses, or an empty list when the file is missing or damaged."""
    if not EXPENSES_PATH.exists():
        return []
    try:
        with open(EXPENSES_PATH, encoding="utf-8") as expenses_file:
            records = json.load(expenses_file)
    except json.JSONDecodeError as error:
        EXPENSES_PATH.replace(BACKUP_PATH)
        print(f"{EXPENSES_PATH.name} is damaged: {error}")
        print(f"It's kept as {BACKUP_PATH.name}, and the tracker starts empty.")
        return []
    return [record | {"amount": Decimal(record["amount"])} for record in records]


def save_expenses(expenses: list[dict]) -> None:
    """Write every expense to the JSON file, with each amount as text."""
    records = [expense | {"amount": str(expense["amount"])} for expense in expenses]
    with open(EXPENSES_PATH, "w", encoding="utf-8") as expenses_file:
        json.dump(records, expenses_file, indent=2)


def load_budgets() -> dict[str, Decimal]:
    """Return the saved budgets, or the starting budgets when there's no file yet."""
    if not BUDGETS_PATH.exists():
        return {
            "Housing": Decimal("1650.00"),
            "Groceries": Decimal("450.00"),
            "Dining": Decimal("200.00"),
            "Transport": Decimal("150.00"),
            "Utilities": Decimal("220.00"),
            "Entertainment": Decimal("100.00"),
        }
    with open(BUDGETS_PATH, encoding="utf-8") as budgets_file:
        saved = json.load(budgets_file)
    return {category: Decimal(amount) for category, amount in saved.items()}


def save_budgets(budgets: dict[str, Decimal]) -> None:
    """Write the budgets to the JSON file, with each amount as text."""
    saved = {category: str(amount) for category, amount in budgets.items()}
    with open(BUDGETS_PATH, "w", encoding="utf-8") as budgets_file:
        json.dump(saved, budgets_file, indent=2)


def export_expenses(expenses: list[dict]) -> None:
    """Write every expense to a CSV file that a spreadsheet can open."""
    fieldnames = ["date", "description", "category", "amount"]
    with open(EXPORT_PATH, "w", encoding="utf-8", newline="") as export_file:
        writer = csv.DictWriter(export_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(expenses)
    print(f"Exported {len(expenses)} expenses to {EXPORT_PATH.name}")

"""Loading and saving the expenses and budgets, in a SQLite database."""

import csv
import json
import sqlite3
from decimal import Decimal
from pathlib import Path

DATA_FOLDER = Path(__file__).parent.parent / "data"
DATABASE_PATH = DATA_FOLDER / "expenses.db"
EXPENSES_PATH = DATA_FOLDER / "expenses.json"
BUDGETS_PATH = DATA_FOLDER / "budgets.json"
EXPORT_PATH = DATA_FOLDER / "expenses.csv"
BACKUP_PATH = DATA_FOLDER / "expenses-backup.json"
SCHEMA = """
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT NOT NULL,
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0)
);
CREATE TABLE IF NOT EXISTS budgets (
    id INTEGER PRIMARY KEY,
    category TEXT NOT NULL UNIQUE,
    amount_cents INTEGER NOT NULL CHECK (amount_cents >= 0)
);
"""


def connect() -> sqlite3.Connection:
    """Open the database, creating its tables the first time."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()
    cursor.executescript(SCHEMA)
    return connection


def fetch_all(query: str, parameters: tuple = ()) -> list[sqlite3.Row]:
    """Run one SELECT query, and return all its rows."""
    connection = connect()
    cursor = connection.cursor()
    cursor.execute(query, parameters)
    rows = cursor.fetchall()
    connection.close()
    return rows


def to_cents(amount: Decimal) -> int:
    """Return an amount as whole cents, such as 8437 for 84.37."""
    return int(amount * 100)


def from_cents(cents: int) -> Decimal:
    """Return whole cents as an exact Decimal amount, such as 84.37 for 8437."""
    return Decimal(cents).scaleb(-2)


def import_json_files() -> None:
    """Copy the expenses and budgets from the JSON files into a new database."""
    if DATABASE_PATH.exists() or not EXPENSES_PATH.exists():
        return
    if BUDGETS_PATH.exists():
        with open(BUDGETS_PATH, encoding="utf-8") as budgets_file:
            saved = json.load(budgets_file)
        save_budgets({category: Decimal(amount) for category, amount in saved.items()})
    try:
        with open(EXPENSES_PATH, encoding="utf-8") as expenses_file:
            records = json.load(expenses_file)
    except json.JSONDecodeError as error:
        EXPENSES_PATH.replace(BACKUP_PATH)
        print(f"{EXPENSES_PATH.name} is damaged: {error}")
        print(f"It's kept as {BACKUP_PATH.name}, and the tracker starts empty.")
        return
    expenses = [record | {"amount": Decimal(record["amount"])} for record in records]
    save_expenses(expenses)
    print(f"Imported {len(records)} expenses from {EXPENSES_PATH.name}.")


def load_expenses() -> list[dict]:
    """Return the saved expenses, in the order they were added."""
    rows = fetch_all("""
        SELECT date, description, category, amount_cents AS amount
        FROM expenses
        ORDER BY id
    """)
    return [dict(row) | {"amount": from_cents(row["amount"])} for row in rows]


def save_expenses(expenses: list[dict]) -> None:
    """Replace the saved expenses with these, in one transaction."""
    rows = [expense | {"amount": to_cents(expense["amount"])} for expense in expenses]
    connection = connect()
    cursor = connection.cursor()
    with connection:
        cursor.execute("DELETE FROM expenses")
        cursor.executemany(
            """
            INSERT INTO expenses (date, description, category, amount_cents)
            VALUES (:date, :description, :category, :amount)
            """,
            rows,
        )
    connection.close()


def load_budgets() -> dict[str, Decimal]:
    """Return the saved budgets, or the starting budgets when none are saved yet."""
    rows = fetch_all("SELECT category, amount_cents FROM budgets ORDER BY id")
    if not rows:
        return {
            "Housing": Decimal("1650.00"),
            "Groceries": Decimal("450.00"),
            "Dining": Decimal("200.00"),
            "Transport": Decimal("150.00"),
            "Utilities": Decimal("220.00"),
            "Entertainment": Decimal("100.00"),
        }
    return {row["category"]: from_cents(row["amount_cents"]) for row in rows}


def save_budgets(budgets: dict[str, Decimal]) -> None:
    """Replace the saved budgets with these, in one transaction."""
    rows = [(category, to_cents(amount)) for category, amount in budgets.items()]
    connection = connect()
    cursor = connection.cursor()
    with connection:
        cursor.execute("DELETE FROM budgets")
        cursor.executemany(
            "INSERT INTO budgets (category, amount_cents) VALUES (?, ?)", rows
        )
    connection.close()


def export_expenses(expenses: list[dict]) -> None:
    """Write every expense to a CSV file that a spreadsheet can open."""
    fieldnames = ["date", "description", "category", "amount"]
    with open(EXPORT_PATH, "w", encoding="utf-8", newline="") as export_file:
        writer = csv.DictWriter(export_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(expenses)
    print(f"Exported {len(expenses)} expenses to {EXPORT_PATH.name}")


def month_totals(month: str) -> dict[str, Decimal]:
    """Return one month's spending in each category, the largest first."""
    rows = fetch_all(
        """
        SELECT category, SUM(amount_cents) AS total
        FROM expenses
        WHERE date LIKE ?
        GROUP BY category
        ORDER BY total DESC
        """,
        (f"{month}-%",),
    )
    return {row["category"]: from_cents(row["total"]) for row in rows}

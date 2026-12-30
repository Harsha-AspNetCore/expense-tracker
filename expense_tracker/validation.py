"""The allowed categories, and the helpers that keep asking until the input is valid."""

from datetime import date, datetime
from decimal import Decimal, InvalidOperation

CATEGORIES = {
    "Housing",
    "Groceries",
    "Dining",
    "Transport",
    "Utilities",
    "Entertainment",
    "Other",
}


def ask_choice(prompt: str, options: set[str]) -> str:
    """Ask until the user types one of the options, and return it."""
    while True:
        choice = input(prompt).strip().title()
        if choice in options:
            return choice
        print("Please choose from:", ", ".join(sorted(options)))


def ask_amount(prompt: str) -> Decimal:
    """Ask until the user types a number, and return it as a Decimal."""
    while True:
        text = input(prompt).strip()
        try:
            amount = Decimal(text)
        except InvalidOperation:
            print("Please type an amount, such as 12.50.")
        else:
            return amount


def ask_date(prompt: str) -> str:
    """Ask for a date, with Enter for today, and return it as YYYY-MM-DD text."""
    while True:
        text = input(prompt).strip()
        if not text:
            return date.today().isoformat()
        try:
            typed = datetime.strptime(text, "%Y-%m-%d")
        except ValueError:
            print("Please type a date, such as 2026-11-24.")
        else:
            return typed.date().isoformat()

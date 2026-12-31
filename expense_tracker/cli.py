"""The Expense Tracker's menu, run with python -m expense_tracker.cli."""

from expense_tracker.reports import (
    list_expenses,
    month_report,
    show_budgets,
    total_spent,
)
from expense_tracker.storage import (
    DATA_FOLDER,
    export_expenses,
    import_json_files,
    load_budgets,
    load_expenses,
    save_budgets,
    save_expenses,
)
from expense_tracker.validation import CATEGORIES, ask_amount, ask_choice, ask_date


def add_expense(expenses: list[dict]) -> None:
    """Ask for one expense and add it, or raise ValueError for an impossible amount."""
    date_text = ask_date("Date (YYYY-MM-DD, Enter for today): ")
    description = input("Description: ").strip()
    category = ask_choice("Category: ", CATEGORIES)
    amount = ask_amount("Amount: $")
    if not amount.is_finite() or amount <= 0:
        raise ValueError(f"the amount must be a number above $0.00, not {amount}")
    if amount != round(amount, 2):
        raise ValueError(f"the amount must be in whole cents, not {amount}")
    expense = {
        "date": date_text,
        "description": description,
        "category": category,
        "amount": amount,
    }
    expenses.append(expense)
    print(f"Added {description}: ${amount:,.2f}")


def main() -> None:
    """Show the banner and run the menu until the user quits."""
    DATA_FOLDER.mkdir(parents=True, exist_ok=True)
    import_json_files()
    budgets = load_budgets()
    save_budgets(budgets)
    expenses = load_expenses()

    print("=" * 40)
    print("Expense Tracker")
    print("=" * 40)
    print("Commands: add, list, total, budgets, report, export, quit")

    while True:
        command = input("\nCommand: ").strip().lower()
        match command:
            case "add":
                try:
                    add_expense(expenses)
                except ValueError as error:
                    print(f"Not added: {error}.")
                else:
                    save_expenses(expenses)
            case "list":
                list_expenses(expenses)
            case "total":
                total = total_spent(expenses)
                print(f"Total spent: ${total:,.2f} in {len(expenses)} expenses")
            case "budgets":
                show_budgets(expenses, budgets)
            case "report":
                month_report(expenses)
            case "export":
                export_expenses(expenses)
            case "quit":
                print("Goodbye.")
                break
            case _:
                print(
                    "Unknown command. Try add, list, total, budgets, report, export or quit."
                )


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nGoodbye.")

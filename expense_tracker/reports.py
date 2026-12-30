"""Totals, budgets and the monthly report."""

from decimal import Decimal


def list_expenses(expenses: list[dict]) -> None:
    """Print every expense in aligned columns."""
    if not expenses:
        print("No expenses yet.")
    for expense in expenses:
        date_text = expense["date"]
        description = expense["description"]
        category = expense["category"]
        amount = expense["amount"]
        print(f"{date_text}  {description:<20}{category:<15}${amount:>9,.2f}")


def total_spent(expenses: list[dict]) -> Decimal:
    """Return the sum of every expense's amount."""
    total = Decimal(0)
    for expense in expenses:
        total += expense["amount"]
    return total


def category_totals(expenses: list[dict]) -> dict[str, Decimal]:
    """Return the total spent in each category that has expenses."""
    totals = {}
    for expense in expenses:
        category = expense["category"]
        amount = expense["amount"]
        totals[category] = totals.get(category, Decimal(0)) + amount
    return totals


def show_budgets(expenses: list[dict], budgets: dict[str, Decimal]) -> None:
    """Print each budget with what's spent and what's left or over."""
    totals = category_totals(expenses)
    for category, budget in budgets.items():
        spent = totals.get(category, Decimal(0))
        left = budget - spent
        if left >= 0:
            status = f"${left:,.2f} left"
        else:
            status = f"OVER by ${spent - budget:,.2f}"
        print(f"{category:<15}${spent:>9,.2f} of ${budget:>9,.2f}  {status}")


def month_report(expenses: list[dict]) -> None:
    """Print one month's spending by category and its largest expense."""
    month = input("Month (YYYY-MM): ").strip()
    month_expenses = [expense for expense in expenses if expense["date"][:7] == month]
    if not month_expenses:
        print(f"No expenses in {month}.")
        return
    totals = category_totals(month_expenses)
    ranked = sorted(totals.items(), key=lambda item: item[1], reverse=True)
    print(f"Spending in {month}")
    for category, amount in ranked:
        print(f"{category:<15}${amount:>9,.2f}")
    print(f"{'Total':<15}${total_spent(month_expenses):>9,.2f}")
    largest = max(month_expenses, key=lambda expense: expense["amount"])
    print("Largest expense:")
    list_expenses([largest])

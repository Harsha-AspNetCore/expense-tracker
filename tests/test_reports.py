from decimal import Decimal

import pytest

from expense_tracker.reports import category_totals, show_budgets, total_spent


def test_total_spent(sample_expenses):
    assert total_spent(sample_expenses) == Decimal("1952.92")


def test_total_of_no_expenses():
    assert total_spent([]) == Decimal(0)


def test_category_totals(sample_expenses):
    assert category_totals(sample_expenses) == {
        "Housing": Decimal("1650.00"),
        "Groceries": Decimal("84.37"),
        "Dining": Decimal("218.55"),
    }


@pytest.mark.parametrize(
    ("category", "budget", "status"),
    [
        pytest.param("Dining", "250.00", "$31.45 left", id="money-left"),
        pytest.param("Dining", "218.55", "$0.00 left", id="exactly-spent"),
        pytest.param("Dining", "200.00", "OVER by $18.55", id="over"),
        pytest.param("Utilities", "220.00", "$220.00 left", id="nothing-spent"),
    ],
)
def test_budget_status(sample_expenses, capsys, category, budget, status):
    show_budgets(sample_expenses, {category: Decimal(budget)})
    assert status in capsys.readouterr().out

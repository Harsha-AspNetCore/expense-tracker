from decimal import Decimal

import pytest

from expense_tracker.cli import add_expense


def test_add_expense(type_answers, capsys):
    type_answers("2026-11-24", "Parking", "transport", "12.50")
    expenses = []
    add_expense(expenses)
    assert len(expenses) == 1
    assert expenses[0]["category"] == "Transport"
    assert expenses[0]["amount"] == Decimal("12.50")
    assert "Added Parking: $12.50" in capsys.readouterr().out


@pytest.mark.parametrize(
    "typed",
    [
        pytest.param("0", id="zero"),
        pytest.param("-18.00", id="negative"),
        pytest.param("NaN", id="not-a-number"),
        pytest.param("Infinity", id="infinity"),
        pytest.param("12.345", id="fraction-of-a-cent"),
    ],
)
def test_impossible_amounts_are_refused(type_answers, typed):
    type_answers("2026-11-24", "Parking", "transport", typed)
    expenses = []
    with pytest.raises(ValueError):
        add_expense(expenses)
    assert expenses == []

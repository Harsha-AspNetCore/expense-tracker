import pytest

from expense_tracker.cli import add_expense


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

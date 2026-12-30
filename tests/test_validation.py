from datetime import date
from unittest.mock import Mock

import pytest

from expense_tracker import validation
from expense_tracker.validation import CATEGORIES, ask_choice, ask_date


@pytest.mark.parametrize(
    ("typed", "expected"),
    [
        pytest.param("dining", "Dining", id="lowercase"),
        pytest.param("  OTHER ", "Other", id="capitals-and-spaces"),
    ],
)
def test_ask_choice_cleans_the_answer(type_answers, typed, expected):
    type_answers(typed)
    assert ask_choice("Category: ", CATEGORIES) == expected


def test_ask_choice_asks_again(type_answers, capsys):
    type_answers("fuel", "transport")
    assert ask_choice("Category: ", CATEGORIES) == "Transport"
    assert "Please choose from:" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("typed", "expected"),
    [
        pytest.param("2026-11-22", "2026-11-22", id="iso-date"),
        pytest.param("2026-11-5", "2026-11-05", id="one-digit-day"),
    ],
)
def test_ask_date_returns_iso_text(type_answers, typed, expected):
    type_answers(typed)
    assert ask_date("Date: ") == expected


def test_ask_date_asks_again(type_answers, capsys):
    type_answers("2026-11-31", "11/22/2026", "2026-11-22")
    assert ask_date("Date: ") == "2026-11-22"
    assert capsys.readouterr().out.count("Please type a date") == 2


def test_enter_gives_today(type_answers, monkeypatch):
    fake_date = Mock()
    fake_date.today.return_value = date(2026, 11, 24)
    monkeypatch.setattr(validation, "date", fake_date)
    type_answers("")
    assert ask_date("Date: ") == "2026-11-24"

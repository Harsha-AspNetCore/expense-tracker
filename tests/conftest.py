from collections.abc import Callable
from decimal import Decimal
from pathlib import Path

import pytest

from expense_tracker import storage


def make_expense(date_text: str, description: str, category: str, amount: str) -> dict:
    """Return one expense dictionary, with its amount as a Decimal."""
    return {
        "date": date_text,
        "description": description,
        "category": category,
        "amount": Decimal(amount),
    }


@pytest.fixture
def sample_expenses() -> list[dict]:
    """Return four of Maya's expenses from November 2026."""
    return [
        make_expense("2026-11-01", "Rent", "Housing", "1650.00"),
        make_expense("2026-11-03", "Weekly groceries", "Groceries", "84.37"),
        make_expense("2026-11-06", "Team dinner", "Dining", "126.40"),
        make_expense("2026-11-14", "Birthday brunch", "Dining", "92.15"),
    ]


@pytest.fixture
def type_answers(monkeypatch: pytest.MonkeyPatch) -> Callable[..., None]:
    """Return a function that makes input give back each answer in turn."""

    def answer(*answers: str) -> None:
        replies = iter(answers)
        monkeypatch.setattr("builtins.input", lambda prompt: next(replies))

    return answer


@pytest.fixture
def data_files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point the storage module's files at a temporary folder, and return it."""
    monkeypatch.setattr(storage, "DATABASE_PATH", tmp_path / "expenses.db")
    monkeypatch.setattr(storage, "EXPENSES_PATH", tmp_path / "expenses.json")
    monkeypatch.setattr(storage, "BUDGETS_PATH", tmp_path / "budgets.json")
    monkeypatch.setattr(storage, "BACKUP_PATH", tmp_path / "expenses-backup.json")
    return tmp_path

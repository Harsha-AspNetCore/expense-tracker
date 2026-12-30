from decimal import Decimal

from expense_tracker.storage import (
    load_budgets,
    load_expenses,
    save_budgets,
    save_expenses,
)


def test_save_and_load_expenses(sample_expenses, data_files):
    save_expenses(sample_expenses)
    assert load_expenses() == sample_expenses


def test_no_expenses_file_yet(data_files):
    assert load_expenses() == []


def test_damaged_file_is_kept_as_a_backup(data_files, capsys):
    (data_files / "expenses.json").write_text("[{", encoding="utf-8")
    assert load_expenses() == []
    assert (data_files / "expenses-backup.json").exists()
    assert "expenses.json is damaged" in capsys.readouterr().out


def test_save_and_load_budgets(data_files):
    budgets = {"Housing": Decimal("1650.00"), "Dining": Decimal("250.00")}
    save_budgets(budgets)
    assert load_budgets() == budgets

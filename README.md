# Expense Tracker

Record what you spend, and check it against monthly budgets, from the terminal.

## Installation

You need [uv](https://docs.astral.sh/uv/) and [Git](https://git-scm.com/).

```shell
git clone https://github.com/Harsha-AspNetCore/expense-tracker.git
cd expense-tracker
uv sync
```

## Usage

```shell
uv run python -m expense_tracker.cli
```

The commands are `add`, `list`, `total`, `budgets`, `report`, `export` and `quit`.

## Running the tests

```shell
uv run pytest
```

To see which lines the tests don't run yet:

```shell
uv run pytest --cov=expense_tracker --cov-report=term-missing
```

Built with Python, and tested with [pytest](https://docs.pytest.org/).

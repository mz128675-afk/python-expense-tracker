# Python Expense Tracker (CLI)

A spending tracker in the terminal — add your expenses, list them, filter by category, see a summary with a per-category breakdown, and delete expenses you entered by mistake. Everything is saved to `expenses.json`, so your expenses are still there the next time you run it.

## Features

- **Add an expense** — description, amount in Rs, one of 6 categories (Food, Transport, Shopping, Bills, Entertainment, Other), date (defaults to today)
- **List all expenses** — newest first, with a running total
- **Filter by category** — see only Food, only Bills, and so on
- **Summary** — total spent, number of expenses, average per expense, biggest expense, and a spending-by-category bar chart with percentages
- **Delete an expense** — pick it by number, confirm, and it is gone
- **Load sample data** — the same 5 sample expenses as the React Expense Tracker (Project #10): Grocery shopping Rs 3,500, Bus fare Rs 200, Electricity bill Rs 4,200, New headphones Rs 2,800, Movie night Rs 1,200 — total **Rs 11,900**; loading twice never duplicates them
- **Validation on every input** — a wrong menu choice, a non-number amount, a bad category, an impossible or future date, or a duplicate expense is re-asked or refused, never crashes; a damaged `expenses.json` starts a fresh empty list with a warning instead of crashing

## Tech used

- Python 3 — standard library only (`json`, `os`, `datetime`), no extra packages to install
- Lists, dictionaries, functions, loops and conditionals — the same ideas as the React expense tracker (Project #10), in Python

## How to run

```bash
python3 expense_tracker.py
```

Pick from the menu: add, list, filter, summary, delete, or load the sample data.

To check the code works:

```bash
python3 test_expense_tracker.py
```

## Sample run

Load the sample data, list it, see the summary, add "Chai with friends" (Rs 250), filter Food, then delete the chai again. Full terminal output is in [`sample_run.txt`](sample_run.txt).

```
$ python3 expense_tracker.py

Welcome to the Expense Tracker!
Add your expenses, see the totals, and find where the money goes.

  1. Add an expense
  2. List all expenses
  3. Expenses by category
  4. Summary (totals + breakdown)
  5. Delete an expense
  6. Load sample data (5 expenses, Rs 11,900)
  0. Exit
Your choice (0-6): 6

  Loaded 5 sample expenses. Total is now Rs 11,900.

  --- Summary ---
  Total spent:   Rs 11,900
  Expenses:      5
  Average each:  Rs 2,380
  Biggest:       Electricity bill — Rs 4,200 (Bills, 2026-11-24)

  Spending by category:
    Bills          ##############################     Rs 4,200  (35%)
    Food           #########################          Rs 3,500  (29%)
    Shopping       ####################               Rs 2,800  (24%)
    Entertainment  #########                          Rs 1,200  (10%)
    Transport      #                                    Rs 200  (2%)

  Added: Chai with friends — Rs 250 (Food, 2026-12-06). Total is now Rs 12,150.
  Deleted. Total is now Rs 11,900.

Goodbye — spend wisely, and come back to log the next expense!
```

## Files

| File | What it is |
|------|-----------|
| `expense_tracker.py` | The program — menu, add/list/filter/summary/delete, saving |
| `sample_run.txt` | Real terminal output of a full sample run (load, list, summary, add, filter, delete) |
| `test_expense_tracker.py` | 32 checks: validation, totals, add/delete, sample data, save/load |
| `expenses.json` | Created on first run — your saved expenses (not in the repo) |
| `README.md` | This file |

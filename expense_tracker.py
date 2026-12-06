#!/usr/bin/env python3
"""Python Expense Tracker (CLI) — Project #20.

Add expenses, list them, filter by category, see a summary with a
per-category breakdown, and delete expenses. Everything is saved to
expenses.json, so your expenses are still there next time you run it.

Run it with:
    python3 expense_tracker.py

Check the code works with:
    python3 test_expense_tracker.py

Only the Python standard library is used (json, os, datetime) —
nothing to install.
"""

import json
import os
from datetime import date, datetime

DATA_FILE = "expenses.json"

CATEGORIES = ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Other"]

# The same 5 sample expenses as the React Expense Tracker (Project #10),
# so the two projects tell the same story. Total: Rs 11,900.
SAMPLE_EXPENSES = [
    {"description": "Grocery shopping", "amount": 3500, "category": "Food", "date": "2026-11-25"},
    {"description": "Bus fare to university", "amount": 200, "category": "Transport", "date": "2026-11-26"},
    {"description": "Electricity bill", "amount": 4200, "category": "Bills", "date": "2026-11-24"},
    {"description": "New headphones", "amount": 2800, "category": "Shopping", "date": "2026-11-23"},
    {"description": "Movie night", "amount": 1200, "category": "Entertainment", "date": "2026-11-22"},
]


# ---------------------------------------------------------------------------
# Data: loading, saving and the maths
# ---------------------------------------------------------------------------

def load_expenses(path=DATA_FILE):
    """Load the saved expenses. Missing or broken file -> empty list."""
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        print(f"Warning: {path} is damaged — starting with an empty list.")
        return []
    if not isinstance(data, list):
        print(f"Warning: {path} has the wrong shape — starting empty.")
        return []
    return [e for e in data if isinstance(e, dict)]


def save_expenses(expenses, path=DATA_FILE):
    """Save the expenses to a JSON file."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(expenses, f, indent=2, ensure_ascii=False)


def next_id(expenses):
    """The next free id (1 more than the biggest id so far)."""
    ids = [e.get("id", 0) for e in expenses if isinstance(e.get("id"), int)]
    return max(ids, default=0) + 1


def format_amount(amount):
    """Rs 11,900 for whole rupees, Rs 250.50 when there are paisas."""
    if float(amount) == int(amount):
        return f"Rs {int(amount):,}"
    return f"Rs {amount:,.2f}"


def total_spent(expenses):
    """Total of all expenses."""
    return sum(float(e["amount"]) for e in expenses)


def totals_by_category(expenses):
    """{category: total} for every category that has at least one expense."""
    totals = {}
    for e in expenses:
        totals[e["category"]] = totals.get(e["category"], 0) + float(e["amount"])
    return totals


def biggest_expense(expenses):
    """The single most expensive expense, or None if there are none."""
    if not expenses:
        return None
    return max(expenses, key=lambda e: float(e["amount"]))


def sorted_expenses(expenses):
    """Newest first (by date, then by id)."""
    return sorted(expenses, key=lambda e: (e["date"], e["id"]), reverse=True)


# ---------------------------------------------------------------------------
# Validation — every check is one small function so tests can call it
# ---------------------------------------------------------------------------

def valid_description(text):
    """A description must be 1-80 characters after trimming spaces."""
    return 1 <= len(text.strip()) <= 80


def valid_amount(text):
    """A valid amount is a number bigger than 0 and at most 10,000,000."""
    try:
        amount = float(text)
    except (TypeError, ValueError):
        return False
    return 0 < amount <= 10_000_000


def valid_category_choice(text):
    """A valid category choice is a number from 1 to 6."""
    try:
        choice = int(text)
    except (TypeError, ValueError):
        return False
    return 1 <= choice <= len(CATEGORIES)


def valid_date(text):
    """A valid date is YYYY-MM-DD, a real calendar date, not in the future."""
    try:
        parsed = datetime.strptime(text.strip(), "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return False
    return parsed <= date.today()


def is_duplicate(expenses, description, amount, expense_date):
    """True if an expense with the same description, amount and date exists."""
    for e in expenses:
        if (
            e["description"].strip().lower() == description.strip().lower()
            and float(e["amount"]) == float(amount)
            and e["date"] == expense_date
        ):
            return True
    return False


# ---------------------------------------------------------------------------
# Actions — pure logic, kept separate from input() so tests can call them
# ---------------------------------------------------------------------------

def add_expense(expenses, description, amount, category, expense_date):
    """Add one expense (raises ValueError on bad data). Returns the new entry."""
    if not valid_description(description):
        raise ValueError("Description must be 1-80 characters.")
    if not (isinstance(amount, (int, float)) and 0 < float(amount) <= 10_000_000):
        raise ValueError("Amount must be a number bigger than 0.")
    if category not in CATEGORIES:
        raise ValueError("Category must be one of: " + ", ".join(CATEGORIES))
    if not valid_date(expense_date):
        raise ValueError("Date must be YYYY-MM-DD and not in the future.")
    if is_duplicate(expenses, description, amount, expense_date):
        raise ValueError("That exact expense is already in the list.")
    entry = {
        "id": next_id(expenses),
        "description": description.strip(),
        "amount": float(amount),
        "category": category,
        "date": expense_date,
    }
    expenses.append(entry)
    return entry


def delete_expense(expenses, expense_id):
    """Delete the expense with this id. Returns True if one was deleted."""
    for i, e in enumerate(expenses):
        if e["id"] == expense_id:
            del expenses[i]
            return True
    return False


def load_sample_data(expenses):
    """Add the 5 sample expenses, skipping any that are already there.
    Returns how many were added."""
    added = 0
    for s in SAMPLE_EXPENSES:
        if not is_duplicate(expenses, s["description"], s["amount"], s["date"]):
            expenses.append(
                {
                    "id": next_id(expenses),
                    "description": s["description"],
                    "amount": float(s["amount"]),
                    "category": s["category"],
                    "date": s["date"],
                }
            )
            added += 1
    return added


# ---------------------------------------------------------------------------
# Display
# ---------------------------------------------------------------------------

def show_expenses(expenses, title="All expenses"):
    """Print a numbered list, newest first."""
    print(f"\n  --- {title} ---")
    if not expenses:
        print("  No expenses yet. Add one, or load the sample data (menu 6).")
        return
    ordered = sorted_expenses(expenses)
    print(f"  {'No.':<4} {'Date':<12} {'Category':<14} {'Amount':>12}   Description")
    print("  " + "-" * 72)
    for i, e in enumerate(ordered, start=1):
        print(
            f"  {i:<4} {e['date']:<12} {e['category']:<14} "
            f"{format_amount(e['amount']):>12}   {e['description']}"
        )
    print(f"  Total: {format_amount(total_spent(expenses))} "
          f"({len(expenses)} expense{'s' if len(expenses) != 1 else ''})")


def show_summary(expenses):
    """Print the totals: overall, per category with a bar, biggest, average."""
    print("\n  --- Summary ---")
    if not expenses:
        print("  No expenses yet — nothing to summarise.")
        return
    total = total_spent(expenses)
    print(f"  Total spent:   {format_amount(total)}")
    print(f"  Expenses:      {len(expenses)}")
    print(f"  Average each:  {format_amount(total / len(expenses))}")
    biggest = biggest_expense(expenses)
    print(f"  Biggest:       {biggest['description']} — "
          f"{format_amount(biggest['amount'])} ({biggest['category']}, {biggest['date']})")
    print("\n  Spending by category:")
    totals = totals_by_category(expenses)
    top = max(totals.values())
    for category, amount in sorted(totals.items(), key=lambda kv: kv[1], reverse=True):
        bar_length = max(1, round(amount / top * 30))
        share = amount / total * 100
        print(f"    {category:<14} {'#' * bar_length:<30} "
              f"{format_amount(amount):>12}  ({share:.0f}%)")


# ---------------------------------------------------------------------------
# Input helpers — a wrong answer is re-asked, never crashes
# ---------------------------------------------------------------------------

def safe_input(prompt):
    """input() that returns None if the input ends (Ctrl+D / piped input)."""
    try:
        return input(prompt)
    except EOFError:
        return None


def ask_menu_choice():
    """Ask for a menu choice (0-6) until a valid one is given."""
    while True:
        choice = safe_input("Your choice (0-6): ")
        if choice is None:
            return "0"
        if choice.strip() in ("0", "1", "2", "3", "4", "5", "6"):
            return choice.strip()
        print("  Please choose one of: 0, 1, 2, 3, 4, 5, 6.")


def ask_description():
    """Ask for a description (1-80 characters)."""
    while True:
        text = safe_input("  Description (e.g. Grocery shopping): ")
        if text is None:
            return None
        if valid_description(text):
            return text.strip()
        print("  Please type a description of 1 to 80 characters.")


def ask_amount():
    """Ask for an amount (a number bigger than 0)."""
    while True:
        text = safe_input("  Amount in Rs (e.g. 250): ")
        if text is None:
            return None
        if valid_amount(text):
            return float(text)
        print("  Please type a number bigger than 0 (e.g. 250 or 250.50).")


def ask_category():
    """Ask for a category by number (1-6)."""
    print("  Categories:")
    for i, name in enumerate(CATEGORIES, start=1):
        print(f"    {i}. {name}")
    while True:
        text = safe_input("  Category (1-6): ")
        if text is None:
            return None
        if valid_category_choice(text):
            return CATEGORIES[int(text) - 1]
        print("  Please choose a number from 1 to 6.")


def ask_date():
    """Ask for a date (YYYY-MM-DD, Enter = today)."""
    today = date.today().isoformat()
    while True:
        text = safe_input(f"  Date [YYYY-MM-DD, Enter = today {today}]: ")
        if text is None:
            return None
        text = text.strip()
        if text == "":
            return today
        if valid_date(text):
            return text
        print("  Please type a real date like 2026-12-06, not in the future.")


def ask_yes_no(prompt):
    """Ask a yes/no question. Returns True only for y/yes."""
    while True:
        answer = safe_input(prompt)
        if answer is None:
            return False
        answer = answer.strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no", ""):
            return False
        print("  Please answer y or n.")


# ---------------------------------------------------------------------------
# Menu actions
# ---------------------------------------------------------------------------

def do_add(expenses):
    """Menu 1: add one expense, saving straight away."""
    print("\n  --- Add an expense ---")
    description = ask_description()
    if description is None:
        return
    amount = ask_amount()
    if amount is None:
        return
    category = ask_category()
    if category is None:
        return
    expense_date = ask_date()
    if expense_date is None:
        return
    try:
        entry = add_expense(expenses, description, amount, category, expense_date)
    except ValueError as e:
        print(f"  Not added: {e}")
        return
    save_expenses(expenses)
    print(f"  Added: {entry['description']} — {format_amount(entry['amount'])} "
          f"({entry['category']}, {entry['date']}). Total is now "
          f"{format_amount(total_spent(expenses))}.")


def do_filter(expenses):
    """Menu 3: show only one category."""
    print("\n  --- Expenses by category ---")
    category = ask_category()
    if category is None:
        return
    matching = [e for e in expenses if e["category"] == category]
    show_expenses(matching, title=f"{category} expenses")


def do_delete(expenses):
    """Menu 5: delete one expense by its list number, with confirmation."""
    if not expenses:
        print("\n  Nothing to delete — the list is empty.")
        return
    ordered = sorted_expenses(expenses)
    show_expenses(expenses)
    while True:
        text = safe_input("  Number to delete (0 to cancel): ")
        if text is None:
            return
        try:
            number = int(text)
        except ValueError:
            print("  Please type a number from the list.")
            continue
        if number == 0:
            print("  Cancelled — nothing deleted.")
            return
        if 1 <= number <= len(ordered):
            break
        print(f"  Please type a number from 1 to {len(ordered)} (or 0 to cancel).")
    entry = ordered[number - 1]
    if ask_yes_no(f"  Delete '{entry['description']}' — "
                  f"{format_amount(entry['amount'])}? (y/N): "):
        delete_expense(expenses, entry["id"])
        save_expenses(expenses)
        print(f"  Deleted. Total is now {format_amount(total_spent(expenses))}.")
    else:
        print("  Cancelled — nothing deleted.")


def show_menu():
    print("=" * 50)
    print("  EXPENSE TRACKER  —  Mirza Zubair")
    print("  Track your spending, see where the money goes")
    print("=" * 50)
    print("  1. Add an expense")
    print("  2. List all expenses")
    print("  3. Expenses by category")
    print("  4. Summary (totals + breakdown)")
    print("  5. Delete an expense")
    print("  6. Load sample data (5 expenses, Rs 11,900)")
    print("  0. Exit")
    print("-" * 50)


def main():
    print("\nWelcome to the Expense Tracker!")
    print("Add your expenses, see the totals, and find where the money goes.")
    expenses = load_expenses()
    if expenses:
        print(f"({len(expenses)} expense{'s' if len(expenses) != 1 else ''} loaded "
              f"from {DATA_FILE} — total {format_amount(total_spent(expenses))}.)")
    while True:
        show_menu()
        choice = ask_menu_choice()
        if choice == "0":
            print("\nGoodbye — spend wisely, and come back to log the next expense!")
            break
        elif choice == "1":
            do_add(expenses)
        elif choice == "2":
            show_expenses(expenses)
        elif choice == "3":
            do_filter(expenses)
        elif choice == "4":
            show_summary(expenses)
        elif choice == "5":
            do_delete(expenses)
        elif choice == "6":
            added = load_sample_data(expenses)
            if added:
                save_expenses(expenses)
                print(f"\n  Loaded {added} sample expense{'s' if added != 1 else ''}. "
                      f"Total is now {format_amount(total_spent(expenses))}.")
            else:
                print("\n  The sample expenses are already in your list — nothing added.")


if __name__ == "__main__":
    main()

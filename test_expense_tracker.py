#!/usr/bin/env python3
"""Tests for the Python Expense Tracker (Project #20).

Run with:
    python3 test_expense_tracker.py

Uses only the standard library (unittest, tempfile, os).
"""

import json
import os
import tempfile
import unittest
from datetime import date, timedelta

import expense_tracker as et


class TestFormatAmount(unittest.TestCase):
    def test_whole_rupees(self):
        self.assertEqual(et.format_amount(3500), "Rs 3,500")
        self.assertEqual(et.format_amount(11900), "Rs 11,900")
        self.assertEqual(et.format_amount(200), "Rs 200")

    def test_paisas(self):
        self.assertEqual(et.format_amount(250.50), "Rs 250.50")
        self.assertEqual(et.format_amount(99.99), "Rs 99.99")

    def test_float_whole_value(self):
        self.assertEqual(et.format_amount(3500.0), "Rs 3,500")


class TestValidation(unittest.TestCase):
    def test_description(self):
        self.assertTrue(et.valid_description("Grocery shopping"))
        self.assertTrue(et.valid_description("x"))
        self.assertFalse(et.valid_description(""))
        self.assertFalse(et.valid_description("   "))
        self.assertFalse(et.valid_description("a" * 81))

    def test_amount(self):
        self.assertTrue(et.valid_amount("250"))
        self.assertTrue(et.valid_amount("250.50"))
        self.assertTrue(et.valid_amount("0.01"))
        self.assertFalse(et.valid_amount("0"))
        self.assertFalse(et.valid_amount("-50"))
        self.assertFalse(et.valid_amount("abc"))
        self.assertFalse(et.valid_amount(""))
        self.assertFalse(et.valid_amount("10000001"))

    def test_category_choice(self):
        self.assertTrue(et.valid_category_choice("1"))
        self.assertTrue(et.valid_category_choice("6"))
        self.assertFalse(et.valid_category_choice("0"))
        self.assertFalse(et.valid_category_choice("7"))
        self.assertFalse(et.valid_category_choice("abc"))
        self.assertFalse(et.valid_category_choice(""))

    def test_date(self):
        self.assertTrue(et.valid_date("2026-11-25"))
        self.assertTrue(et.valid_date(date.today().isoformat()))
        self.assertFalse(et.valid_date("2026-13-01"))   # no month 13
        self.assertFalse(et.valid_date("2026-02-30"))   # no 30 Feb
        self.assertFalse(et.valid_date("25-11-2026"))   # wrong order
        self.assertFalse(et.valid_date("not a date"))
        self.assertFalse(et.valid_date(""))
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        self.assertFalse(et.valid_date(tomorrow))       # future dates rejected


class TestMaths(unittest.TestCase):
    def setUp(self):
        self.expenses = [
            {"id": 1, "description": "Grocery", "amount": 3500, "category": "Food", "date": "2026-11-25"},
            {"id": 2, "description": "Bus fare", "amount": 200, "category": "Transport", "date": "2026-11-26"},
            {"id": 3, "description": "Electricity", "amount": 4200, "category": "Bills", "date": "2026-11-24"},
            {"id": 4, "description": "Chai", "amount": 150, "category": "Food", "date": "2026-11-26"},
        ]

    def test_total_spent(self):
        self.assertEqual(et.total_spent(self.expenses), 8050)

    def test_total_spent_empty(self):
        self.assertEqual(et.total_spent([]), 0)

    def test_totals_by_category(self):
        totals = et.totals_by_category(self.expenses)
        self.assertEqual(totals, {"Food": 3650, "Transport": 200, "Bills": 4200})

    def test_biggest_expense(self):
        biggest = et.biggest_expense(self.expenses)
        self.assertEqual(biggest["description"], "Electricity")
        self.assertEqual(biggest["amount"], 4200)

    def test_biggest_expense_empty(self):
        self.assertIsNone(et.biggest_expense([]))

    def test_sorted_newest_first(self):
        ordered = et.sorted_expenses(self.expenses)
        self.assertEqual([e["id"] for e in ordered], [4, 2, 1, 3])

    def test_next_id(self):
        self.assertEqual(et.next_id(self.expenses), 5)
        self.assertEqual(et.next_id([]), 1)


class TestAddAndDelete(unittest.TestCase):
    def setUp(self):
        self.expenses = []

    def test_add_returns_entry_with_id(self):
        entry = et.add_expense(self.expenses, "Chai", 150, "Food", "2026-11-26")
        self.assertEqual(entry["id"], 1)
        self.assertEqual(entry["amount"], 150.0)
        self.assertEqual(len(self.expenses), 1)

    def test_add_trims_description(self):
        entry = et.add_expense(self.expenses, "  Chai  ", 150, "Food", "2026-11-26")
        self.assertEqual(entry["description"], "Chai")

    def test_add_rejects_bad_description(self):
        with self.assertRaises(ValueError):
            et.add_expense(self.expenses, "", 150, "Food", "2026-11-26")

    def test_add_rejects_bad_amount(self):
        with self.assertRaises(ValueError):
            et.add_expense(self.expenses, "Chai", 0, "Food", "2026-11-26")
        with self.assertRaises(ValueError):
            et.add_expense(self.expenses, "Chai", -50, "Food", "2026-11-26")

    def test_add_rejects_bad_category(self):
        with self.assertRaises(ValueError):
            et.add_expense(self.expenses, "Chai", 150, "Travel", "2026-11-26")

    def test_add_rejects_bad_date(self):
        with self.assertRaises(ValueError):
            et.add_expense(self.expenses, "Chai", 150, "Food", "2026-02-30")

    def test_add_rejects_duplicate(self):
        et.add_expense(self.expenses, "Chai", 150, "Food", "2026-11-26")
        with self.assertRaises(ValueError):
            et.add_expense(self.expenses, "chai", 150, "Food", "2026-11-26")
        self.assertEqual(len(self.expenses), 1)

    def test_delete_existing(self):
        et.add_expense(self.expenses, "Chai", 150, "Food", "2026-11-26")
        et.add_expense(self.expenses, "Bus fare", 200, "Transport", "2026-11-26")
        self.assertTrue(et.delete_expense(self.expenses, 1))
        self.assertEqual(len(self.expenses), 1)
        self.assertEqual(self.expenses[0]["description"], "Bus fare")

    def test_delete_missing_id(self):
        self.assertFalse(et.delete_expense(self.expenses, 99))
        self.assertFalse(et.delete_expense(self.expenses, 1))


class TestSampleData(unittest.TestCase):
    def test_sample_total_matches_react_tracker(self):
        total = sum(s["amount"] for s in et.SAMPLE_EXPENSES)
        self.assertEqual(total, 11900)
        self.assertEqual(len(et.SAMPLE_EXPENSES), 5)

    def test_sample_categories_are_valid(self):
        for s in et.SAMPLE_EXPENSES:
            self.assertIn(s["category"], et.CATEGORIES)

    def test_load_sample_adds_five(self):
        expenses = []
        added = et.load_sample_data(expenses)
        self.assertEqual(added, 5)
        self.assertEqual(et.total_spent(expenses), 11900)

    def test_load_sample_twice_adds_nothing_second_time(self):
        expenses = []
        et.load_sample_data(expenses)
        added = et.load_sample_data(expenses)
        self.assertEqual(added, 0)
        self.assertEqual(len(expenses), 5)

    def test_load_sample_keeps_existing_expenses(self):
        expenses = []
        et.add_expense(expenses, "Chai", 150, "Food", "2026-11-26")
        added = et.load_sample_data(expenses)
        self.assertEqual(added, 5)
        self.assertEqual(len(expenses), 6)


class TestSaveAndLoad(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "expenses.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_save_then_load_round_trip(self):
        expenses = []
        et.add_expense(expenses, "Chai", 150, "Food", "2026-11-26")
        et.add_expense(expenses, "Bus fare", 200, "Transport", "2026-11-26")
        et.save_expenses(expenses, self.path)
        loaded = et.load_expenses(self.path)
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0]["description"], "Chai")
        self.assertEqual(et.total_spent(loaded), 350)

    def test_load_missing_file_is_empty(self):
        self.assertEqual(et.load_expenses(self.path), [])

    def test_load_corrupt_file_is_empty(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("{not valid json")
        self.assertEqual(et.load_expenses(self.path), [])

    def test_load_wrong_shape_is_empty(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump({"not": "a list"}, f)
        self.assertEqual(et.load_expenses(self.path), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)

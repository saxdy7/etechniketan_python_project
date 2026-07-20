import os
import unittest
import datetime
from models import Expense
from tracker import ExpenseTracker

class TestExpenseTracker(unittest.TestCase):
    def setUp(self):
        self.test_csv = "test_expenses.csv"
        # Ensure any leftover file is deleted
        if os.path.exists(self.test_csv):
            os.remove(self.test_csv)
        self.tracker = ExpenseTracker(csv_filepath=self.test_csv)

    def tearDown(self):
        # Cleanup test CSV file
        if os.path.exists(self.test_csv):
            os.remove(self.test_csv)

    def test_expense_creation_and_attributes(self):
        expense = Expense(101, "Lunch", 45.50, "Food", "17-07-2026")
        self.assertEqual(expense.id, 101)
        self.assertEqual(expense.title, "Lunch")
        self.assertEqual(expense.amount, 45.50)
        self.assertEqual(expense.category, "Food")
        self.assertEqual(expense.date, "17-07-2026")

    def test_date_validation(self):
        self.assertTrue(Expense.validate_date("17-07-2026"))
        self.assertTrue(Expense.validate_date("31-12-2025"))
        self.assertFalse(Expense.validate_date("32-07-2026"))
        # Invalid format
        self.assertFalse(Expense.validate_date("17/07/2026"))
        self.assertFalse(Expense.validate_date("2026-07-17"))
        self.assertFalse(Expense.validate_date("17-07-26"))
        self.assertFalse(Expense.validate_date("1-1-2026"))
        self.assertFalse(Expense.validate_date("invalid-date"))

    def test_add_expense_auto_id_and_date(self):
        # First expense should be 101
        exp1 = self.tracker.add_expense("Lunch", 42.50, "Food", "")
        self.assertEqual(exp1.id, 101)
        # Check auto-date matches current date in DD-MM-YYYY format
        expected_date = datetime.datetime.now().strftime("%d-%m-%Y")
        self.assertEqual(exp1.date, expected_date)

        # Second expense should be 102
        exp2 = self.tracker.add_expense("Rent", 1500.00, "Housing", "01-07-2026")
        self.assertEqual(exp2.id, 102)
        self.assertEqual(exp2.date, "01-07-2026")

    def test_add_expense_validation(self):
        # Negative amount
        with self.assertRaises(ValueError):
            self.tracker.add_expense("Invalid", -10.0, "Food", "17-07-2026")
        # Invalid date format
        with self.assertRaises(ValueError):
            self.tracker.add_expense("Invalid", 10.0, "Food", "17/07/26")

    def test_get_expense_by_id(self):
        exp = self.tracker.add_expense("Lunch", 42.50, "Food", "17-07-2026")
        found = self.tracker.get_expense_by_id(101)
        self.assertEqual(found.title, "Lunch")
        
        not_found = self.tracker.get_expense_by_id(999)
        self.assertIsNone(not_found)

    def test_update_expense(self):
        self.tracker.add_expense("Lunch", 42.50, "Food", "17-07-2026")
        
        # Test updating fields
        success = self.tracker.update_expense(101, title="Team Dinner", amount=60.00, category="Social", date_str="18-07-2026")
        self.assertTrue(success)
        
        exp = self.tracker.get_expense_by_id(101)
        self.assertEqual(exp.title, "Team Dinner")
        self.assertEqual(exp.amount, 60.00)
        self.assertEqual(exp.category, "Social")
        self.assertEqual(exp.date, "18-07-2026")

        # Test partial updates (leave blank/None)
        self.tracker.update_expense(101, title="Dinner Only")
        self.assertEqual(exp.title, "Dinner Only")
        self.assertEqual(exp.amount, 60.00)  # Unchanged

        # Test update not found ID
        self.assertFalse(self.tracker.update_expense(999, title="Nowhere"))

    def test_delete_expense(self):
        self.tracker.add_expense("Lunch", 42.50, "Food", "17-07-2026")
        self.assertEqual(len(self.tracker.expenses), 1)
        
        success = self.tracker.delete_expense(101)
        self.assertTrue(success)
        self.assertEqual(len(self.tracker.expenses), 0)

        # Deleting non-existent ID
        self.assertFalse(self.tracker.delete_expense(999))

    def test_get_summary(self):
        self.tracker.add_expense("Lunch", 42.50, "Food", "17-07-2026")
        self.tracker.add_expense("Rent", 1500.00, "Rent", "01-07-2026")
        self.tracker.add_expense("Snack", 10.00, "Food", "17-07-2026")
        
        summary = self.tracker.get_summary()
        self.assertEqual(summary["total_expenditure"], 1552.50)
        self.assertEqual(summary["total_items"], 3)
        self.assertEqual(summary["category_breakdown"]["Food"], 52.50)
        self.assertEqual(summary["category_breakdown"]["Rent"], 1500.00)

    def test_data_persistence(self):
        # Add some records and save
        self.tracker.add_expense("Lunch", 42.50, "Food", "17-07-2026")
        self.tracker.add_expense("Rent", 1500.00, "Rent", "01-07-2026")
        self.tracker.save_to_csv()

        # Load into a new tracker instance reading the same file
        new_tracker = ExpenseTracker(csv_filepath=self.test_csv)
        self.assertEqual(len(new_tracker.expenses), 2)
        
        e1 = new_tracker.get_expense_by_id(101)
        self.assertEqual(e1.title, "Lunch")
        self.assertEqual(e1.amount, 42.50)
        self.assertEqual(e1.category, "Food")
        self.assertEqual(e1.date, "17-07-2026")

if __name__ == "__main__":
    unittest.main()

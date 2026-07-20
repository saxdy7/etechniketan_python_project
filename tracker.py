import os
import csv
import datetime
from models import Expense

class ExpenseTracker:
    """
    Manages in-memory collection of Expense objects and handles file persistence.
    """
    def __init__(self, csv_filepath: str = "expenses.csv"):
        self.csv_filepath = csv_filepath
        self.expenses = []
        self.load_from_csv()

    def load_from_csv(self):
        """
        Loads all expense records from the CSV file. If the file does not exist,
        initializes with an empty list.
        """
        self.expenses = []
        if not os.path.exists(self.csv_filepath):
            return
        
        try:
            with open(self.csv_filepath, mode="r", newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                # Verify that expected headers exist
                expected_headers = {"id", "title", "amount", "category", "date"}
                if reader.fieldnames and expected_headers.issubset(set(reader.fieldnames)):
                    for row in reader:
                        try:
                            self.expenses.append(Expense.from_dict(row))
                        except (ValueError, KeyError):
                            # Skip corrupted rows gracefully
                            pass
        except Exception:
            # If there is a file read error, we treat it as empty or log/ignore gracefully
            pass

    def save_to_csv(self):
        """
        Saves all current in-memory expenses to the CSV file.
        """
        try:
            with open(self.csv_filepath, mode="w", newline="", encoding="utf-8") as f:
                fieldnames = ["id", "title", "amount", "category", "date"]
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for expense in self.expenses:
                    writer.writerow(expense.to_dict())
        except Exception as e:
            raise IOError(f"Failed to save data to {self.csv_filepath}: {e}")

    def generate_next_id(self) -> int:
        """
        Generates a unique expense ID. Starts at 101 if no expenses exist,
        otherwise finds the maximum ID and increments it.
        """
        if not self.expenses:
            return 101
        return max(expense.id for expense in self.expenses) + 1

    def add_expense(self, title: str, amount: float, category: str, date_str: str) -> Expense:
        """
        Validates date, auto-assigns ID, and appends a new expense.
        If date_str is blank, auto-assigns current date.
        """
        # Auto-date fallback
        if not date_str or date_str.strip() == "":
            current_date = datetime.datetime.now().strftime("%d-%m-%Y")
            date_str = current_date
            # Log/print notification handled in main.py, but we set it here
        else:
            date_str = date_str.strip()
            if not Expense.validate_date(date_str):
                raise ValueError("Invalid date format. Must strictly be DD-MM-YYYY.")

        expense_id = self.generate_next_id()
        
        # Validate amount
        if amount < 0:
            raise ValueError("Amount cannot be negative.")

        new_expense = Expense(
            expense_id=expense_id,
            title=title.strip(),
            amount=amount,
            category=category.strip(),
            date=date_str
        )
        self.expenses.append(new_expense)
        return new_expense

    def get_expense_by_id(self, expense_id: int) -> Expense:
        """
        Searches for an expense by its unique identifier.
        """
        for expense in self.expenses:
            if expense.id == expense_id:
                return expense
        return None

    def update_expense(self, expense_id: int, title: str = None, amount: float = None, category: str = None, date_str: str = None) -> bool:
        """
        Updates fields of an existing expense in memory.
        Returns True if successful, False if the expense is not found.
        """
        expense = self.get_expense_by_id(expense_id)
        if not expense:
            return False

        if title is not None:
            expense.title = title.strip()
        if amount is not None:
            if amount < 0:
                raise ValueError("Amount cannot be negative.")
            expense.amount = amount
        if category is not None:
            expense.category = category.strip()
        if date_str is not None:
            date_str = date_str.strip()
            if not Expense.validate_date(date_str):
                raise ValueError("Invalid date format. Must strictly be DD-MM-YYYY.")
            expense.date = date_str

        return True

    def delete_expense(self, expense_id: int) -> bool:
        """
        Removes an expense from the collection in memory.
        Returns True if deleted, False if not found.
        """
        expense = self.get_expense_by_id(expense_id)
        if expense:
            self.expenses.remove(expense)
            return True
        return False

    def get_summary(self) -> dict:
        """
        Calculates budget summary metrics:
        - Grand combined total expenditures
        - Total active unique tracked items count
        - Category-wise spending breakdown
        """
        total_expenditure = sum(e.amount for e in self.expenses)
        total_items = len(self.expenses)
        
        category_breakdown = {}
        for e in self.expenses:
            cat = e.category
            category_breakdown[cat] = category_breakdown.get(cat, 0.0) + e.amount

        return {
            "total_expenditure": total_expenditure,
            "total_items": total_items,
            "category_breakdown": category_breakdown
        }

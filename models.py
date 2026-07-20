import datetime

class Expense:
    """
    Represents an individual expense transaction.
    """
    def __init__(self, expense_id: int, title: str, amount: float, category: str, date: str):
        self.id = expense_id
        self.title = title
        self.amount = amount
        self.category = category
        self.date = date

    @staticmethod
    def validate_date(date_str: str) -> bool:
        """
        Validates if a date string strictly matches the DD-MM-YYYY format and is a valid calendar date.
        """
        if len(date_str) != 10:
            return False
        try:
            # Strictly check format DD-MM-YYYY
            datetime.datetime.strptime(date_str, "%d-%m-%Y")
            # Extra checks for separators
            if date_str[2] != '-' or date_str[5] != '-':
                return False
            return True
        except ValueError:
            return False

    def to_dict(self) -> dict:
        """
        Serializes the Expense object to a dictionary for CSV storage.
        """
        return {
            "id": str(self.id),
            "title": self.title,
            "amount": f"{self.amount:.2f}",
            "category": self.category,
            "date": self.date
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Expense':
        """
        Deserializes a CSV row dictionary back into an Expense object.
        """
        return cls(
            expense_id=int(data["id"]),
            title=data["title"],
            amount=float(data["amount"]),
            category=data["category"],
            date=data["date"]
        )

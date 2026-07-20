import sys
import datetime
from tracker import ExpenseTracker
from models import Expense

def get_valid_choice() -> int:
    """
    Prompts user for menu option and validates it is an integer between 1 and 7.
    """
    while True:
        try:
            choice_str = input("Choose option (1-7): ").strip()
            if not choice_str:
                continue
            choice = int(choice_str)
            if 1 <= choice <= 7:
                return choice
            else:
                print("--> [ERROR]: Please enter a number between 1 and 7.")
        except ValueError:
            print("--> [ERROR]: Invalid option format. Please enter a valid integer.")

def prompt_amount(prompt_str: str, allow_blank: bool = False) -> float:
    """
    Prompts user for amount and loops until a valid float >= 0 is entered.
    """
    while True:
        try:
            val = input(prompt_str).strip()
            if allow_blank and val == "":
                return None
            amount = float(val)
            if amount < 0:
                print("--> [ERROR]: Amount cannot be negative. Please enter a positive amount.")
                continue
            return amount
        except ValueError:
            print("--> [ERROR]: Invalid monetary value. Please enter a valid numerical decimal amount.")

def prompt_date(prompt_str: str, allow_blank: bool = False) -> str:
    """
    Prompts user for date in DD-MM-YYYY format and loops until valid.
    """
    while True:
        val = input(prompt_str).strip()
        if val == "":
            if allow_blank:
                return ""
            else:
                print("--> [ERROR]: Date cannot be empty.")
                continue
        if Expense.validate_date(val):
            return val
        else:
            print("--> [ERROR]: Invalid date format. Must strictly be DD-MM-YYYY.")

def prompt_int(prompt_str: str) -> int:
    """
    Prompts user for an integer ID and loops until valid.
    """
    while True:
        try:
            val = input(prompt_str).strip()
            if not val:
                print("--> [ERROR]: ID cannot be empty.")
                continue
            return int(val)
        except ValueError:
            print("--> [ERROR]: Invalid ID value. Please enter a valid numeric integer.")

def display_table(expenses):
    """
    Displays expenses in a beautiful, structured tabular format.
    """
    if not expenses:
        print("\n--- No expense records found. ---\n")
        return

    # Calculate column widths
    id_label = "ID"
    title_label = "Title"
    amount_label = "Amount"
    category_label = "Category"
    date_label = "Date"

    id_w = max(len(id_label), *(len(str(e.id)) for e in expenses))
    title_w = max(len(title_label), *(len(e.title) for e in expenses))
    amount_w = max(len(amount_label), *(len(f"₹{e.amount:,.2f}") for e in expenses))
    category_w = max(len(category_label), *(len(e.category) for e in expenses))
    date_w = max(len(date_label), *(len(e.date) for e in expenses))

    # Build border
    border = f"+-{'-'*id_w}-+-{'-'*title_w}-+-{'-'*amount_w}-+-{'-'*category_w}-+-{'-'*date_w}-+"
    
    # Print headers
    print(border)
    print(f"| {id_label:<{id_w}} | {title_label:<{title_w}} | {amount_label:<{amount_w}} | {category_label:<{category_w}} | {date_label:<{date_w}} |")
    print(border)
    
    # Print rows
    for e in expenses:
        amt_str = f"₹{e.amount:,.2f}"
        print(f"| {e.id:<{id_w}} | {e.title:<{title_w}} | {amt_str:<{amount_w}} | {e.category:<{category_w}} | {e.date:<{date_w}} |")
        
    print(border)
    print()

def main():
    import sys
    # Reconfigure stdout to support unicode (specifically the rupee symbol) on all platforms/shells
    if hasattr(sys.stdout, 'reconfigure'):
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass
            
    tracker = ExpenseTracker()
    
    while True:
        print("=== PERSONAL EXPENSE TRACKER ===")
        print("1. Add New Expense")
        print("2. View All Expenses")
        print("3. Search Expense")
        print("4. Update Expense")
        print("5. Delete Expense")
        print("6. View Summary Metrics")
        print("7. Exit & Save Data")
        
        choice = get_valid_choice()
        
        if choice == 1:
            title = input("Enter Expense Title: ").strip()
            while not title:
                print("--> [ERROR]: Title cannot be empty.")
                title = input("Enter Expense Title: ").strip()
                
            amount = prompt_amount("Enter Expense Amount: ")
            category = input("Enter Expense Category: ").strip()
            while not category:
                print("--> [ERROR]: Category cannot be empty.")
                category = input("Enter Expense Category: ").strip()
                
            date_input = prompt_date("Enter Expense Date (DD-MM-YYYY) or leave blank for today: ", allow_blank=True)
            
            if date_input == "":
                current_date = datetime.datetime.now().strftime("%d-%m-%Y")
                print(f"--> [SYSTEM]: Blank detected. Auto-assigned current timestamp date: {current_date}")
                date_input = current_date
            
            try:
                new_exp = tracker.add_expense(title, amount, category, date_input)
                print(f"Success: New record securely appended! [Generated ID: {new_exp.id}]\n")
            except Exception as e:
                print(f"--> [ERROR]: Could not add expense: {e}\n")
                
        elif choice == 2:
            print("\n========================= ALL EXPENSE RECORDS =========================")
            display_table(tracker.expenses)
            
        elif choice == 3:
            search_id = prompt_int("Enter Expense ID to search: ")
            expense = tracker.get_expense_by_id(search_id)
            if expense:
                print("\n-----------------------------------")
                print("Expense Record Found:")
                print(f"ID       : {expense.id}")
                print(f"Title    : {expense.title}")
                print(f"Amount   : ₹{expense.amount:,.2f}")
                print(f"Category : {expense.category}")
                print(f"Date     : {expense.date}")
                print("-----------------------------------\n")
            else:
                print(f"--> [ERROR]: Expense with ID {search_id} not found.\n")
                
        elif choice == 4:
            update_id = prompt_int("Enter Expense ID to update: ")
            expense = tracker.get_expense_by_id(update_id)
            if not expense:
                print(f"--> [ERROR]: Expense with ID {update_id} not found.\n")
                continue
                
            print(f"Updating Expense {update_id}. Press Enter/leave blank to keep current values.")
            
            new_title = input(f"Enter New Title (leave blank to keep '{expense.title}'): ").strip()
            if not new_title:
                new_title = None
                
            new_amount = prompt_amount(f"Enter New Amount (leave blank to keep '₹{expense.amount:,.2f}'): ", allow_blank=True)
            
            new_category = input(f"Enter New Category (leave blank to keep '{expense.category}'): ").strip()
            if not new_category:
                new_category = None
                
            new_date = prompt_date(f"Enter New Date (DD-MM-YYYY) (leave blank to keep '{expense.date}'): ", allow_blank=True)
            if not new_date:
                new_date = None
                
            try:
                tracker.update_expense(
                    expense_id=update_id,
                    title=new_title,
                    amount=new_amount,
                    category=new_category,
                    date_str=new_date
                )
                print(f"Success: Expense record {update_id} updated successfully!\n")
            except Exception as e:
                print(f"--> [ERROR]: Could not update expense: {e}\n")
                
        elif choice == 5:
            delete_id = prompt_int("Enter Expense ID to delete: ")
            if tracker.delete_expense(delete_id):
                print(f"Success: Expense record {delete_id} deleted successfully!\n")
            else:
                print(f"--> [ERROR]: Expense with ID {delete_id} not found.\n")
                
        elif choice == 6:
            summary = tracker.get_summary()
            print("\n=================== FINANCIAL TELEMETRY DASHBOARD ===================")
            print("--- COMPREHENSIVE STATUS SUMMARY ---")
            print(f"Grand Combined Total Expenditures : ₹{summary['total_expenditure']:,.2f}")
            print(f"Total Active Unique Tracked Items : {summary['total_items']} Records")
            print("--- DYNAMIC CATEGORY-WISE BREAKDOWN ---")
            for cat, total in summary['category_breakdown'].items():
                print(f"{cat} : ₹{total:,.2f}")
            print("=====================================================================\n")
            
        elif choice == 7:
            try:
                tracker.save_to_csv()
                print("Success: Data saved successfully. Exiting program. Goodbye!")
            except Exception as e:
                print(f"--> [ERROR]: Could not save data: {e}. Data might be lost.")
            sys.exit(0)

if __name__ == "__main__":
    main()

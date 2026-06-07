# ============================================================
#  PROJECT 1 – EXPENSE TRACKER
#  Tools  : Python, File Handling (CSV)
#  Author : (Your Name)
#  Purpose: Add expenses, store them in a file, display summary
# ============================================================

# ── IMPORTS ──────────────────────────────────────────────────
import csv          # Built-in module to read/write CSV files
import os           # Built-in module to check if a file exists
from datetime import date   # To automatically record today's date


# ── CONSTANTS ────────────────────────────────────────────────
# The name of the file where all expenses will be saved.
# Using a constant makes it easy to change the filename in one place.
FILE_NAME = "expenses.csv"

# These are the column headers for our CSV file.
HEADERS = ["Date", "Category", "Description", "Amount"]


# ── FUNCTION 1: Initialize the file ──────────────────────────
def initialize_file():
    """
    Creates the CSV file with header row if it doesn't exist yet.
    
    WHY: If we try to read a file that doesn't exist, Python will crash
         with a FileNotFoundError. This function prevents that.
    
    HOW: os.path.exists() checks whether the file is already on disk.
         If not, we create it and write the header row.
    """
    if not os.path.exists(FILE_NAME):
        # 'w' mode  → write mode (creates the file)
        # newline='' → prevents extra blank lines on Windows
        with open(FILE_NAME, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(HEADERS)   # Write column titles
        print(f"[INFO] File '{FILE_NAME}' created.\n")


# ── FUNCTION 2: Add an expense ────────────────────────────────
def add_expense():
    """
    Asks the user for expense details and appends them to the CSV file.
    
    KEY CONCEPTS USED:
      • input()       – reads text typed by the user
      • float()       – converts the text amount to a decimal number
      • try/except    – handles wrong input gracefully (e.g. "abc" instead of 9.99)
      • 'a' file mode – APPEND mode, adds a new row without deleting old data
      • date.today()  – automatically fills in today's date
    """
    print("\n--- Add New Expense ---")

    # Get the category (e.g. Food, Transport, Bills)
    category = input("Category (e.g. Food / Transport / Bills): ").strip().title()
    if not category:
        category = "General"   # Default if user just presses Enter

    # Get a short description
    description = input("Description (e.g. Lunch at Subway): ").strip()
    if not description:
        description = "No description"

    # Get the amount – must be a positive number
    while True:   # Keep asking until valid input is given
        try:
            amount = float(input("Amount (₹): "))
            if amount <= 0:
                print("[ERROR] Amount must be greater than 0. Try again.")
                continue
            break   # Exit the loop once valid amount is entered
        except ValueError:
            # ValueError happens when float() can't convert the input
            print("[ERROR] Please enter a numeric value (e.g. 150.50).")

    # Automatically use today's date so the user doesn't have to type it
    today = date.today()   # Returns a date object like 2025-06-07

    # 'a' (append) mode adds a new row at the END of the file
    # It does NOT overwrite existing data – that's what makes it safe to use
    with open(FILE_NAME, mode='a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([today, category, description, f"{amount:.2f}"])
        # f"{amount:.2f}" formats the number to always show 2 decimal places

    print(f"\n✅ Expense of ₹{amount:.2f} added under '{category}'.")


# ── FUNCTION 3: View all expenses ────────────────────────────
def view_expenses():
    """
    Reads the CSV file and prints every expense in a neat table.
    
    KEY CONCEPTS USED:
      • 'r' file mode  – read mode
      • csv.DictReader – reads each row as a dictionary {column: value}
                         so we can access data by column name, not index
      • f-strings      – for clean, aligned formatting
    """
    print("\n--- All Expenses ---")

    # 'r' (read) mode – we only want to read, not change anything
    with open(FILE_NAME, mode='r') as file:
        reader = csv.DictReader(file)   # DictReader uses the first row as keys
        rows = list(reader)             # Convert to a list so we can check length

    if not rows:
        print("No expenses recorded yet.")
        return   # Exit the function early if the file is empty

    # Print a formatted table header
    print(f"\n{'#':<4} {'Date':<12} {'Category':<15} {'Description':<25} {'Amount':>10}")
    print("-" * 68)

    for i, row in enumerate(rows, start=1):
        # enumerate() gives us a counter (i) along with each row
        print(
            f"{i:<4} "                          # Row number, left-aligned in 4 chars
            f"{row['Date']:<12} "               # Date
            f"{row['Category']:<15} "           # Category
            f"{row['Description']:<25} "        # Description
            f"₹{float(row['Amount']):>9.2f}"    # Amount, right-aligned, 2 decimal places
        )

    print("-" * 68)


# ── FUNCTION 4: Display summary ───────────────────────────────
def display_summary():
    """
    Calculates and displays:
      1. Total amount spent overall
      2. Total spent per category
      3. The most expensive single expense
    
    KEY CONCEPTS USED:
      • Dictionary to group spending by category
      • max()  – finds the largest value
      • sorted() – arranges categories from highest to lowest spend
    """
    print("\n--- Expense Summary ---")

    with open(FILE_NAME, mode='r') as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    if not rows:
        print("No expenses to summarize yet.")
        return

    total = 0.0                # Running total of all expenses
    category_totals = {}       # Dictionary: { "Food": 450.0, "Transport": 200.0, ... }
    most_expensive = None      # Will hold the single most expensive row

    for row in rows:
        amount = float(row['Amount'])   # Convert string back to float for math
        total += amount

        # Group by category using a dictionary
        cat = row['Category']
        if cat not in category_totals:
            category_totals[cat] = 0.0   # Initialize category if seen for first time
        category_totals[cat] += amount

        # Track the most expensive expense
        if most_expensive is None or amount > float(most_expensive['Amount']):
            most_expensive = row

    # ── Print results ──
    print(f"\n💰 Total Spent       : ₹{total:.2f}")
    print(f"📝 Total Transactions: {len(rows)}")
    print(f"📊 Average per Entry : ₹{total / len(rows):.2f}")

    print("\n📂 Spending by Category:")
    # Sort categories from highest spend to lowest for easy reading
    for cat, cat_total in sorted(category_totals.items(), key=lambda x: x[1], reverse=True):
        percentage = (cat_total / total) * 100
        print(f"   {cat:<20} ₹{cat_total:>8.2f}  ({percentage:.1f}%)")

    if most_expensive:
        print(
            f"\n🔺 Biggest Expense   : ₹{float(most_expensive['Amount']):.2f} "
            f"— {most_expensive['Description']} ({most_expensive['Date']})"
        )


# ── FUNCTION 5: Delete an expense ────────────────────────────
def delete_expense():
    """
    Lets the user delete a specific expense by its row number.
    
    KEY CONCEPTS USED:
      • Read all rows into memory
      • Remove the chosen row from the list
      • Write the entire list back to the file (overwrite with 'w' mode)
    
    NOTE: This is a common pattern when editing CSV files – Python has no
          built-in way to delete a single line from the middle of a file,
          so we rewrite the whole file after removing the unwanted row.
    """
    view_expenses()   # Show expenses so the user knows which number to delete

    with open(FILE_NAME, mode='r') as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    if not rows:
        return

    try:
        choice = int(input("\nEnter the # of the expense to delete (0 to cancel): "))
        if choice == 0:
            return
        if choice < 1 or choice > len(rows):
            print("[ERROR] Invalid number.")
            return
    except ValueError:
        print("[ERROR] Please enter a valid number.")
        return

    removed = rows.pop(choice - 1)   # Remove the row at that index (0-based)

    # Rewrite the entire file with the updated list
    with open(FILE_NAME, mode='w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=HEADERS)
        writer.writeheader()          # Write column headers first
        writer.writerows(rows)        # Write all remaining rows

    print(f"\n🗑️  Deleted: {removed['Description']} — ₹{removed['Amount']}")


# ── MAIN MENU ─────────────────────────────────────────────────
def main():
    """
    The entry point of the program.
    Shows a menu in a loop until the user chooses to exit.
    
    KEY CONCEPT: while True creates an infinite loop; 'break' exits it.
    """
    initialize_file()   # Always run this first to ensure the file exists

    print("=" * 40)
    print("   💸 EXPENSE TRACKER – Project 1")
    print("=" * 40)

    while True:
        # Display menu options
        print("\nWhat would you like to do?")
        print("  1. Add Expense")
        print("  2. View All Expenses")
        print("  3. View Summary")
        print("  4. Delete an Expense")
        print("  5. Exit")

        choice = input("\nEnter your choice (1-5): ").strip()

        if choice == '1':
            add_expense()
        elif choice == '2':
            view_expenses()
        elif choice == '3':
            display_summary()
        elif choice == '4':
            delete_expense()
        elif choice == '5':
            print("\n👋 Goodbye! Keep tracking your expenses!\n")
            break   # Exit the while loop → program ends
        else:
            print("[ERROR] Invalid choice. Please enter a number between 1 and 5.")


# ── PROGRAM ENTRY POINT ───────────────────────────────────────
# This block runs ONLY when you execute this file directly (python expense_tracker.py)
# It does NOT run if another Python file imports this file as a module.
# This is a Python best practice you'll see in every professional project.
if __name__ == "__main__":
    main()

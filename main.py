
import csv
import mysql.connector
from chatbot import ExpenseChatbot
from datetime import datetime
from decimal import Decimal, InvalidOperation
from advanced_features import (
    add_account,
    account_balances,
    savings_menu,               
    add_recurring_transaction,
    show_recurring_transactions,
    process_recurring_transactions,
    show_dashboard,
)

# ---------------- DATABASE CONNECTION ----------------

def connect_db():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root",
            database="expense_tracker"
        )
        return connection
    except mysql.connector.Error as error:
        print("Database connection failed:", error)
        return None


# ---------------- INPUT HELPERS ----------------

def get_amount(message):
    while True:
        try:
            amount = Decimal(input(message).strip())
            if amount <= 0:
                print("Amount must be greater than zero.")
                continue
            if not amount.is_finite():
                print("Enter a valid amount.")
                continue
            return amount
        except InvalidOperation:
            print("Please enter a valid number.")


def get_month():
    while True:
        month = input("Enter month (YYYY-MM): ").strip()
        try:
            datetime.strptime(month, "%Y-%m")
            return month
        except ValueError:
            print("Invalid month. Example: 2026-10")


def get_date():
    while True:
        date_text = input(
            "Enter date (YYYY-MM-DD), or press Enter for today: "
        ).strip()

        if not date_text:
            return datetime.today().date()

        try:
            return datetime.strptime(
                date_text, "%Y-%m-%d"
            ).date()
        except ValueError:
            print("Invalid date. Example: 2026-10-16")


# ---------------- ACCOUNT SELECTION ----------------

def choose_account(connection):
    """Let the user select an account. Returns None if no accounts exist."""
    cursor = connection.cursor()
    try:
        cursor.execute(
            
            "SELECT account_id, account_name FROM accounts ORDER BY account_name"
        )
        accounts = cursor.fetchall()

        if not accounts:
            print("No accounts found. Transaction will be saved without an account.")
            return None

        print("\nAvailable accounts:")
        for account_id, account_name in accounts:
            print(f"{account_id}. {account_name}")

        valid_ids = {int(row[0]) for row in accounts}
        while True:
            choice = input("Choose account ID (or press Enter for no account): ").strip()
            if not choice:
                return None
            try:
                account_id = int(choice)
            except ValueError:
                print("Please enter a valid account ID.")
                continue
            if account_id in valid_ids:
                return account_id
            print("That account ID is not in the list.")
    except mysql.connector.Error as error:
        print("Could not load accounts:", error)
        print("Transaction will be saved without an account.")
        return None
    finally:
        cursor.close()


# ---------------- ADD TRANSACTION ----------------

def add_transaction(connection, transaction_type):
    cursor = connection.cursor()

    try:
        transaction_date = get_date()
        amount = get_amount("Enter amount (₹): ")

        category = input("Enter category (e.g., Food, Travel, Salary): ").strip()
        if not category:
            print("Category cannot be empty.")
            return

        description = input("Enter description: ").strip()
        account_id = choose_account(connection)

        cursor.execute("""
            INSERT INTO transactions
            (transaction_date, transaction_type, amount,
             category, description, account_id)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            transaction_date,
            transaction_type,
            amount,
            category,
            description,
            account_id
        ))

        connection.commit()
        print(f"{transaction_type} added successfully!")

    except mysql.connector.Error as error:
        connection.rollback()
        print("Unable to add transaction:", error)
    finally:
        cursor.close()


# ---------------- VIEW TRANSACTIONS ----------------

def view_transactions(connection):
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT id, transaction_date, transaction_type,
                   amount, category, description
            FROM transactions
            ORDER BY transaction_date DESC, id DESC
        """)

        rows = cursor.fetchall()

        if not rows:
            print("No transactions found.")
            return

        print("\n" + "-" * 100)
        print(
            f"{'ID':<5}{'Date':<13}{'Type':<12}"
            f"{'Amount':<13}{'Category':<20}Description"
        )
        print("-" * 100)

        for row in rows:
            print(
                f"{row[0]:<5}{str(row[1]):<13}"
                f"{row[2]:<12}₹{row[3]:<12.2f}"
                f"{row[4]:<20}{row[5] or ''}"
            )

    except mysql.connector.Error as error:
        print("Unable to fetch transactions:", error)
    finally:
        cursor.close()


# ---------------- EDIT TRANSACTION ----------------

def edit_transaction(connection):
    cursor = connection.cursor()

    try:
        transaction_id = int(input("Enter transaction ID to edit: "))

        cursor.execute("""
            SELECT id, transaction_date, transaction_type,
                   amount, category, description
            FROM transactions
            WHERE id = %s
        """, (transaction_id,))

        row = cursor.fetchone()

        if not row:
            print("Transaction not found.")
            return

        print("Press Enter to keep the current value.")
        print("Current date:", row[1])
        print("Current type:", row[2])
        print("Current amount:", row[3])
        print("Current category:", row[4])
        print("Current description:", row[5] or "")

        date_text = input("New date (YYYY-MM-DD): ").strip()
        if date_text:
            new_date = datetime.strptime(
                date_text, "%Y-%m-%d"
            ).date()
        else:
            new_date = row[1]

        type_text = input("New type (Income/Expense): ").strip()
        if type_text:
            if type_text.lower() not in ("income", "expense"):
                print("Type must be Income or Expense.")
                return
            new_type = type_text.capitalize()
        else:
            new_type = row[2]

        amount_text = input("New amount: ").strip()
        if amount_text:
            try:
                new_amount = Decimal(amount_text)
                if not new_amount.is_finite() or new_amount <= 0:
                    print("Amount must be greater than zero.")
                    return
            except InvalidOperation:
                print("Invalid amount.")
                return
        else:
            new_amount = row[3]

        category_text = input("New category: ").strip()
        new_category = category_text or row[4]

        description_text = input("New description: ").strip()
        new_description = (
            description_text if description_text else row[5]
        )

        cursor.execute("""
            UPDATE transactions
            SET transaction_date = %s,
                transaction_type = %s,
                amount = %s,
                category = %s,
                description = %s
            WHERE id = %s
        """, (
            new_date, new_type, new_amount, new_category,
            new_description, transaction_id
        ))

        connection.commit()
        print("Transaction updated successfully!")

    except ValueError:
        connection.rollback()
        print("Invalid ID or date.")
    except mysql.connector.Error as error:
        connection.rollback()
        print("Unable to edit transaction:", error)
    finally:
        cursor.close()


# ---------------- DELETE TRANSACTION ----------------

def delete_transaction(connection):
    cursor = connection.cursor()

    try:
        transaction_id = int(input("Enter transaction ID to delete: "))

        cursor.execute("""
            SELECT id, transaction_type, amount, category
            FROM transactions
            WHERE id = %s
        """, (transaction_id,))

        row = cursor.fetchone()

        if not row:
            print("Transaction not found.")
            return

        print(
            f"Selected: {row[1]}, ₹{row[2]}, category: {row[3]}"
        )

        confirm = input("Delete this transaction? (yes/no): ").strip()

        if confirm.lower() == "yes":
            cursor.execute(
                "DELETE FROM transactions WHERE id = %s",
                (transaction_id,)
            )
            connection.commit()
            print("Transaction deleted.")
        else:
            print("Deletion cancelled.")

    except ValueError:
        print("Please enter a valid transaction ID.")
    except mysql.connector.Error as error:
        connection.rollback()
        print("Unable to delete transaction:", error)
    finally:
        cursor.close()


# ---------------- ACCOUNT BALANCE ----------------

def view_balance(connection):
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT
                COALESCE(SUM(
                    CASE WHEN transaction_type = 'Income'
                         THEN amount ELSE 0 END
                ), 0),
                COALESCE(SUM(
                    CASE WHEN transaction_type = 'Expense'
                         THEN amount ELSE 0 END
                ), 0)
            FROM transactions
        """)

        income, expenses = cursor.fetchone()
        balance = income - expenses

        print("\n------ ACCOUNT SUMMARY ------")
        print(f"Total Income:   ₹{income:.2f}")
        print(f"Total Expenses: ₹{expenses:.2f}")
        print(f"Current Balance: ₹{balance:.2f}")

    except mysql.connector.Error as error:
        print("Unable to calculate balance:", error)
    finally:
        cursor.close()


# ---------------- SEARCH TRANSACTIONS ----------------

def search_transactions(connection):
    cursor = connection.cursor()

    try:
        keyword = input(
            "Search by category or description: "
        ).strip()

        transaction_type = input(
            "Filter type (Income/Expense/All): "
        ).strip().capitalize()

        if transaction_type not in ("Income", "Expense", "All"):
            transaction_type = "All"

        sql = """
            SELECT id, transaction_date, transaction_type,
                   amount, category, description
            FROM transactions
            WHERE (category LIKE %s OR description LIKE %s)
        """
        params = [f"%{keyword}%", f"%{keyword}%"]

        if transaction_type != "All":
            sql += " AND transaction_type = %s"
            params.append(transaction_type)

        sql += " ORDER BY transaction_date DESC, id DESC"

        cursor.execute(sql, tuple(params))
        rows = cursor.fetchall()

        if not rows:
            print("No matching transactions.")
            return

        for row in rows:
            print(
                f"ID: {row[0]} | Date: {row[1]} | "
                f"{row[2]} | ₹{row[3]:.2f} | "
                f"{row[4]} | {row[5] or ''}"
            )

    except mysql.connector.Error as error:
        print("Search failed:", error)
    finally:
        cursor.close()


# ---------------- SET MONTHLY BUDGET ----------------

def set_budget(connection):
    cursor = connection.cursor()

    try:
        month = get_month()
        category = input("Enter budget category: ").strip()

        if not category:
            print("Category cannot be empty.")
            return

        amount = get_amount("Enter monthly budget (₹): ")

        cursor.execute("""
            INSERT INTO budgets
                (budget_month, category, budget_amount)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE
                budget_amount = %s
        """, (month, category, amount, amount))

        connection.commit()
        print("Monthly budget saved successfully.")

    except mysql.connector.Error as error:
        connection.rollback()
        print("Unable to save budget:", error)
    finally:
        cursor.close()


# ---------------- BUDGET STATUS ----------------

def budget_status(connection):
    cursor = connection.cursor()

    try:
        month = get_month()

        cursor.execute("""
            SELECT b.category, b.budget_amount,
                   COALESCE(SUM(t.amount), 0)
            FROM budgets b
            LEFT JOIN transactions t
              ON t.category = b.category
             AND t.transaction_type = 'Expense'
             AND DATE_FORMAT(t.transaction_date, '%Y-%m')
                 = b.budget_month
            WHERE b.budget_month = %s
            GROUP BY b.id, b.category, b.budget_amount
            ORDER BY b.category
        """, (month,))

        rows = cursor.fetchall()

        if not rows:
            print("No budgets found for this month.")
            return

        print(f"\nBudget report for {month}")

        for category, budget, spent in rows:
            budget = Decimal(str(budget))
            spent = Decimal(str(spent))
            remaining = budget - spent

            print(f"\nCategory: {category}")
            print(f"Budget: ₹{budget:.2f}")
            print(f"Spent: ₹{spent:.2f}")
            print(f"Remaining: ₹{remaining:.2f}")

            if spent > budget:
                print("WARNING: Budget exceeded!")
            elif spent >= budget * Decimal("0.80"):
                print("Warning: You have used at least 80% of your budget.")
            else:
                print("Status: Within budget.")

    except mysql.connector.Error as error:
        print("Unable to retrieve budget status:", error)
    finally:
        cursor.close()


# ---------------- MONTHLY FINANCIAL REPORT ----------------

def monthly_report(connection):
    cursor = connection.cursor()

    try:
        month = get_month()

        cursor.execute("""
            SELECT transaction_type, COALESCE(SUM(amount), 0)
            FROM transactions
            WHERE DATE_FORMAT(transaction_date, '%Y-%m') = %s
            GROUP BY transaction_type
        """, (month,))

        totals = {
            "Income": Decimal("0.00"),
            "Expense": Decimal("0.00")
        }

        for transaction_type, amount in cursor.fetchall():
            totals[transaction_type] = Decimal(str(amount))

        income = totals["Income"]
        expenses = totals["Expense"]
        savings = income - expenses

        print(f"\n------ REPORT FOR {month} ------")
        print(f"Income:   ₹{income:.2f}")
        print(f"Expenses: ₹{expenses:.2f}")
        print(f"Net savings: ₹{savings:.2f}")

        if income > 0:
            savings_rate = savings / income * Decimal("100")
            print(f"Savings rate: {savings_rate:.2f}%")
        else:
            print("Savings rate: Not available (no income recorded).")

        cursor.execute("""
            SELECT category, SUM(amount) AS total
            FROM transactions
            WHERE transaction_type = 'Expense'
              AND DATE_FORMAT(transaction_date, '%Y-%m') = %s
            GROUP BY category
            ORDER BY total DESC
        """, (month,))

        categories = cursor.fetchall()

        print("\nExpenses by category:")
        if not categories:
            print("No expenses recorded.")
        else:
            for category, total in categories:
                print(f"{category}: ₹{total:.2f}")

    except mysql.connector.Error as error:
        print("Unable to generate report:", error)
    finally:
        cursor.close()


# ---------------- EXPORT TO CSV ----------------

def export_transactions(connection):
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT id, transaction_date, transaction_type,
                   amount, category, description
            FROM transactions
            ORDER BY transaction_date DESC, id DESC
        """)

        rows = cursor.fetchall()

        filename = "expense_transactions.csv"

        with open(
            filename, "w", newline="", encoding="utf-8-sig"
        ) as file:
            writer = csv.writer(file)
            writer.writerow([
                "ID", "Date", "Type",
                "Amount", "Category", "Description"
            ])

            for row in rows:
                writer.writerow(row)

        print(f"Export completed: {filename}")
        print("The file is saved in your current working directory.")

    except (mysql.connector.Error, OSError) as error:
        print("Unable to export transactions:", error)
    finally:
        cursor.close()


# ---------------- MAIN MENU ----------------

def main():
    connection = connect_db()

    if connection is None:
        print("Check your MySQL server, password, and database.")
        return

    try:
        while True:
            print("\n======================================")
            print("      PERSONAL EXPENSE TRACKER")
            print("======================================")
            print("1. Add Income")
            print("2. Add Expense")
            print("3. View All Transactions")
            print("4. Edit Transaction")
            print("5. Delete Transaction")
            print("6. View Account Balance")
            print("7. Search Transactions")
            print("8. Set Monthly Budget")
            print("9. View Budget Status")
            print("10. Monthly Financial Report")
            print("11. Export Transactions to CSV")
            print("12. Chat with Expense Assistant")
            print("13. Exit")
            print("======================================")

            choice = input("Enter your choice (1-13): ").strip()

            if choice == "1":
                add_transaction(connection, "Income")
            elif choice == "2":
                add_transaction(connection, "Expense")
            elif choice == "3":
                view_transactions(connection)
            elif choice == "4":
                edit_transaction(connection)
            elif choice == "5":
                delete_transaction(connection)
            elif choice == "6":
                view_balance(connection)
            elif choice == "7":
                search_transactions(connection)
            elif choice == "8":
                set_budget(connection)
            elif choice == "9":
                budget_status(connection)
            elif choice == "10":
                monthly_report(connection)
            elif choice == "11":
                export_transactions(connection)
            elif choice == "12":
                ExpenseChatbot(connection).run()
            elif choice == "13":
                print("Thank you for using Personal Expense Tracker!")
                break
            else:
                print("Invalid choice. Please enter 1-13.")

    except KeyboardInterrupt:
        print("\nProgram stopped.")
    finally:
        connection.close()
        print("Database connection closed.")


if __name__ == "__main__":
    main()

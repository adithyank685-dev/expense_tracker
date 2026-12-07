
# advanced_features.py

import calendar
from datetime import date
from decimal import Decimal, InvalidOperation
import matplotlib.pyplot as plt


# ---------- COMMON HELPERS ----------

def choose_category(connection, transaction_type):
    """Show categories stored in MySQL and return the selected name."""
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT category_name
            FROM categories
            WHERE category_type IN (%s, 'Both')
            ORDER BY category_name
        """, (transaction_type,))

        categories = [row[0] for row in cursor.fetchall()]

        if not categories:
            print("No categories found. Add categories in MySQL first.")
            return None

        print("\nAvailable categories:")
        for index, category in enumerate(categories, start=1):
            print(f"{index}. {category}")

        try:
            choice = int(input("Choose category number: "))
            if 1 <= choice <= len(categories):
                return categories[choice - 1]
        except ValueError:
            pass

        print("Invalid category selection.")
        return None
    finally:
        cursor.close()


def choose_account(connection):
    """Return the selected account ID."""
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT account_id, account_name, account_type
            FROM accounts
            ORDER BY account_name
        """)
        accounts = cursor.fetchall()

        if not accounts:
            print("No accounts found.")
            return None

        print("\nAvailable accounts:")
        for index, account in enumerate(accounts, start=1):
            print(f"{index}. {account[1]} ({account[2]})")

        try:
            choice = int(input("Choose account number: "))
            if 1 <= choice <= len(accounts):
                return accounts[choice - 1][0]
        except ValueError:
            pass

        print("Invalid account selection.")
        return None
    finally:
        cursor.close()


# ---------- ACCOUNT MANAGEMENT ----------

def add_account(connection):
    name = input("Account name: ").strip()
    if not name:
        print("Account name cannot be empty.")
        return

    print("1. Cash  2. Bank  3. Digital Wallet  4. Other")
    types = {
        "1": "Cash",
        "2": "Bank",
        "3": "Digital Wallet",
        "4": "Other"
    }
    account_type = types.get(input("Choose account type: ").strip())

    if not account_type:
        print("Invalid account type.")
        return

    try:
        opening_balance = Decimal(
            input("Opening balance (₹): ").strip()
        )
        if not opening_balance.is_finite():
            raise ValueError
    except (ValueError, InvalidOperation):
        print("Enter a valid opening balance.")
        return

    cursor = connection.cursor()
    try:
        cursor.execute("""
            INSERT INTO accounts
                (account_name, account_type, opening_balance)
            VALUES (%s, %s, %s)
        """, (name, account_type, opening_balance))
        connection.commit()
        print("Account added.")
    except Exception as error:
        connection.rollback()
        print("Could not add account:", error)
    finally:
        cursor.close()


def account_balances(connection):
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT
                a.account_name,
                a.account_type,
                a.opening_balance
                + COALESCE(SUM(
                    CASE
                        WHEN t.transaction_type = 'Income'
                            THEN t.amount
                        WHEN t.transaction_type = 'Expense'
                            THEN -t.amount
                        ELSE 0
                    END
                ), 0) AS current_balance
            FROM accounts a
            LEFT JOIN transactions t
                ON t.account_id = a.account_id
            GROUP BY
                a.account_id, a.account_name,
                a.account_type, a.opening_balance
            ORDER BY a.account_name
        """)

        rows = cursor.fetchall()
        print("\n------ ACCOUNT BALANCES ------")
        for name, account_type, balance in rows:
            print(f"{name} ({account_type}): ₹{balance:.2f}")

        if not rows:
            print("No accounts available.")
    except Exception as error:
        print("Unable to calculate account balances:", error)
    finally:
        cursor.close()


# ---------- SAVINGS GOALS ----------

def savings_menu(connection):
    print("\n--- SAVINGS GOALS ---")
    print("1. Add a savings goal")
    print("2. Add money to a goal")
    print("3. View savings progress")

    choice = input("Choose an option: ").strip()

    if choice == "1":
        add_savings_goal(connection)
    elif choice == "2":
        contribute_to_goal(connection)
    elif choice == "3":
        show_savings_goals(connection)
    else:
        print("Invalid choice.")


def add_savings_goal(connection):
    name = input("Goal name (e.g. Buy a laptop): ").strip()

    try:
        target = Decimal(input("Target amount (₹): ").strip())
        if not name or not target.is_finite() or target <= 0:
            print("Enter a goal name and a positive target amount.")
            return
    except (ValueError, InvalidOperation):
        print("Invalid target amount.")
        return

    target_text = input(
        "Target date (YYYY-MM-DD), or Enter to skip: "
    ).strip()

    try:
        target_date = (
            date.fromisoformat(target_text) if target_text else None
        )
    except ValueError:
        print("Invalid date.")
        return

    cursor = connection.cursor()
    try:
        cursor.execute("""
            INSERT INTO savings_goals
                (goal_name, target_amount, target_date)
            VALUES (%s, %s, %s)
        """, (name, target, target_date))
        connection.commit()
        print("Savings goal added.")
    except Exception as error:
        connection.rollback()
        print("Unable to add goal:", error)
    finally:
        cursor.close()


def contribute_to_goal(connection):
    show_savings_goals(connection)

    try:
        goal_id = int(input("Enter goal ID: "))
        amount = Decimal(input("Contribution amount (₹): ").strip())
        if not amount.is_finite() or amount <= 0:
            print("Contribution must be positive.")
            return
    except (ValueError, InvalidOperation):
        print("Enter a valid ID and amount.")
        return

    cursor = connection.cursor()
    try:
        cursor.execute("""
            SELECT target_amount, saved_amount
            FROM savings_goals
            WHERE goal_id = %s AND status = 'Active'
        """, (goal_id,))
        goal = cursor.fetchone()

        if not goal:
            print("Active goal not found.")
            return

        target, saved = map(Decimal, map(str, goal))
        new_saved = saved + amount
        status = "Completed" if new_saved >= target else "Active"

        cursor.execute("""
            UPDATE savings_goals
            SET saved_amount = %s, status = %s
            WHERE goal_id = %s
        """, (new_saved, status, goal_id))
        connection.commit()
        print("Contribution recorded.")
    except Exception as error:
        connection.rollback()
        print("Unable to update goal:", error)
    finally:
        cursor.close()


def show_savings_goals(connection):
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT goal_id, goal_name, target_amount,
                   saved_amount, target_date, status
            FROM savings_goals
            ORDER BY goal_id
        """)
        goals = cursor.fetchall()

        if not goals:
            print("No savings goals yet.")
            return

        print("\n------ SAVINGS PROGRESS ------")
        for goal_id, name, target, saved, due, status in goals:
            target = Decimal(str(target))
            saved = Decimal(str(saved))
            remaining = max(Decimal("0"), target - saved)
            percent = min(100, float(saved / target * 100)) if target else 0

            print(f"\nID: {goal_id} | {name}")
            print(f"Saved: ₹{saved:.2f} / ₹{target:.2f}")
            print(f"Remaining: ₹{remaining:.2f}")
            print(f"Progress: {percent:.1f}%")
            print(f"Target date: {due or 'Not set'} | Status: {status}")
    except Exception as error:
        print("Unable to retrieve goals:", error)
    finally:
        cursor.close()


# ---------- RECURRING TRANSACTIONS ----------

def add_recurring_transaction(connection):
    title = input("Payment name (e.g. Monthly Rent): ").strip()
    if not title:
        print("Name cannot be empty.")
        return

    transaction_type = input("Type (Income/Expense): ").strip().capitalize()
    if transaction_type not in ("Income", "Expense"):
        print("Type must be Income or Expense.")
        return

    category = choose_category(connection, transaction_type)
    if category is None:
        return

    try:
        amount = Decimal(input("Amount (₹): ").strip())
        if not amount.is_finite() or amount <= 0:
            print("Amount must be positive.")
            return
        due_date = date.fromisoformat(
            input("First due date (YYYY-MM-DD): ").strip()
        )
    except (ValueError, InvalidOperation):
        print("Invalid amount or date.")
        return

    print("1. Daily  2. Weekly  3. Monthly  4. Yearly")
    frequencies = {
        "1": "Daily", "2": "Weekly",
        "3": "Monthly", "4": "Yearly"
    }
    frequency = frequencies.get(input("Frequency: ").strip())

    if not frequency:
        print("Invalid frequency.")
        return

    account_id = choose_account(connection)
    if account_id is None:
        return

    cursor = connection.cursor()
    try:
        cursor.execute("""
            INSERT INTO recurring_transactions
                (title, transaction_type, amount, category,
                 frequency, next_due_date, account_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            title, transaction_type, amount, category,
            frequency, due_date, account_id
        ))
        connection.commit()
        print("Recurring transaction scheduled.")
    except Exception as error:
        connection.rollback()
        print("Unable to schedule transaction:", error)
    finally:
        cursor.close()


def advance_due_date(due_date, frequency):
    """Calculate the next scheduled date."""
    from datetime import timedelta

    if frequency == "Daily":
        return due_date + timedelta(days=1)
    if frequency == "Weekly":
        return due_date + timedelta(weeks=1)

    if frequency == "Monthly":
        month_index = due_date.month - 1 + 1
        year = due_date.year + month_index // 12
        month = month_index % 12 + 1
        day = min(due_date.day, calendar.monthrange(year, month)[1])
        return date(year, month, day)

    year = due_date.year + 1
    day = min(due_date.day, calendar.monthrange(year, due_date.month)[1])
    return date(year, due_date.month, day)


def process_recurring_transactions(connection):
    """Create due transactions once and advance each schedule."""
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT recurring_id, title, transaction_type, amount,
                   category, frequency, next_due_date, account_id
            FROM recurring_transactions
            WHERE active = TRUE AND next_due_date <= %s
            ORDER BY next_due_date, recurring_id
        """, (date.today(),))

        schedules = cursor.fetchall()
        created = 0

        for schedule in schedules:
            (
                recurring_id, title, transaction_type, amount,
                category, frequency, due_date, account_id
            ) = schedule

            while due_date <= date.today():
                cursor.execute("""
                    INSERT INTO transactions
                        (transaction_date, transaction_type, amount,
                         category, description, account_id)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    due_date, transaction_type, amount,
                    category, f"Recurring: {title}", account_id
                ))
                created += 1
                due_date = advance_due_date(due_date, frequency)

            cursor.execute("""
                UPDATE recurring_transactions
                SET next_due_date = %s
                WHERE recurring_id = %s
            """, (due_date, recurring_id))

        connection.commit()

        if created:
            print(f"{created} due recurring transaction(s) recorded.")
        else:
            print("No recurring transactions are due.")
    except Exception as error:
        connection.rollback()
        print("Unable to process recurring transactions:", error)
    finally:
        cursor.close()


def show_recurring_transactions(connection):
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT recurring_id, title, transaction_type,
                   amount, frequency, next_due_date, active
            FROM recurring_transactions
            ORDER BY next_due_date
        """)
        rows = cursor.fetchall()

        if not rows:
            print("No recurring transactions scheduled.")
            return

        for row in rows:
            print(
                f"ID {row[0]} | {row[1]} | {row[2]} | "
                f"₹{row[3]:.2f} | {row[4]} | "
                f"Next due: {row[5]} | Active: {row[6]}"
            )
    except Exception as error:
        print("Unable to show schedules:", error)
    finally:
        cursor.close()


# ---------- MONTHLY DASHBOARD ----------

def show_dashboard(connection):
    month = input("Dashboard month (YYYY-MM): ").strip()

    try:
        datetime_value = date.fromisoformat(month + "-01")
    except ValueError:
        print("Enter the month as YYYY-MM, e.g. 2026-10.")
        return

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
            WHERE DATE_FORMAT(transaction_date, '%Y-%m') = %s
        """, (month,))
        income, expenses = map(Decimal, map(str, cursor.fetchone()))
        savings = income - expenses

        print(f"\n====== FINANCIAL DASHBOARD: {month} ======")
        print(f"Income:   ₹{income:.2f}")
        print(f"Expenses: ₹{expenses:.2f}")
        print(f"Net savings: ₹{savings:.2f}")

        cursor.execute("""
            SELECT category, SUM(amount)
            FROM transactions
            WHERE transaction_type = 'Expense'
              AND DATE_FORMAT(transaction_date, '%Y-%m') = %s
            GROUP BY category
            ORDER BY SUM(amount) DESC
        """, (month,))
        category_rows = cursor.fetchall()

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
        """, (month,))
        budget_rows = cursor.fetchall()

        print("\nBudget warnings:")
        if not budget_rows:
            print("No budgets set for this month.")
        else:
            for category, limit, spent in budget_rows:
                limit = Decimal(str(limit))
                spent = Decimal(str(spent))

                if spent > limit:
                    print(f"OVER BUDGET: {category}")
                elif spent >= limit * Decimal("0.8"):
                    print(f"WARNING: {category} has reached 80% of its budget.")
                else:
                    print(f"OK: {category}")

        if not category_rows:
            print("No expenses available to chart.")
            return

        labels = [row[0] for row in category_rows]
        values = [float(row[1]) for row in category_rows]

        # Chart 1: income vs expenses vs savings
        plt.figure(figsize=(7, 4))
        plt.bar(
            ["Income", "Expenses", "Net Savings"],
            [float(income), float(expenses), float(savings)]
        )
        plt.title(f"Monthly Financial Summary - {month}")
        plt.ylabel("Amount (₹)")
        plt.tight_layout()
        plt.show()

        # Chart 2: spending by category
        plt.figure(figsize=(8, 5))
        plt.barh(labels[::-1], values[::-1])
        plt.title(f"Spending by Category - {month}")
        plt.xlabel("Amount (₹)")
        plt.tight_layout()
        plt.show()

    except Exception as error:
        print("Unable to generate dashboard:", error)
    finally:
        cursor.close()


# Import datetime for the dashboard date validation
from datetime import date

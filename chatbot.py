
import random
import re
from datetime import date
from decimal import Decimal, InvalidOperation
import nltk
from nltk.tokenize import word_tokenize


class POSTagger:

    def tag_words(self, text):
        tokens = word_tokenize(text)
        tagged_words = nltk.pos_tag(tokens)
        return tagged_words

    def extract_amount(self, text):
        tagged_words = self.tag_words(text)

        for word, tag in tagged_words:
            if tag == "CD":
                try:
                    amount = Decimal(word.replace(",", ""))

                    if amount > 0:
                        return amount

                except InvalidOperation:
                    continue

        matches = re.findall(
            r"(?:₹|rs\.?|inr\s*)?\s*([0-9][0-9,]*(?:\.[0-9]+)?)",
            text,
            re.IGNORECASE,
        )
        for match in matches:
            try:
                amount = Decimal(match.replace(",", ""))
                if amount > 0:
                    return amount
            except InvalidOperation:
                continue

        return None


# ==========================================
# GREETINGS CLASS
# ==========================================

class Greetings:

    def detect_greeting(self, message):

        text = message.lower().strip()

        greetings = {
            "hi": ["Hello! How can I help you?", "Hi! Welcome back!"],
            "hello": ["Hello! Nice to meet you!"],
            "hey": ["Hey! What can I do for you?"],
            "good morning": ["Good morning! Have a great day!"],
            "good evening": ["Good evening! How can I help?"],
            "good afternoon": ["Good afternoon!"],
            "how are you": ["I'm just a bot, but I'm here to help you!"],
            "what's up": ["Not much, just helping you track your expenses!"],
            "how's it going": ["I'm doing well, thank you!"],
            "nice to meet you": ["Nice to meet you too!"],
            "goodbye": ["Goodbye! Have a great day!", "See you later!"],
            "bye": ["Bye! Take care!", "See you soon!"],
            "thank you": ["You're welcome!", "No problem!"],
            "thanks": ["You're welcome!", "No problem!"],
            "thank you very much": ["You're very welcome!", "Glad I could help!"],
            "thanks a lot": ["You're very welcome!", "Glad I could help!"],
            "thank you so much": ["You're very welcome!", "Glad I could help!"],
            "thanks so much": ["You're very welcome!", "Glad I could help!"],
            "thank you for your help": ["You're very welcome!", "Glad I could help!"]
        }

        for greeting, responses in greetings.items():
            if text == greeting:
                return random.choice(responses)

        return None


# ==========================================
# EXPENSE CHATBOT CLASS
# ==========================================

class ExpenseChatbot:

    def __init__(self, connection):

        self.connection = connection
        self.state = "idle"
        self.data = {}

        self.greetings = Greetings()
        self.pos_tagger = POSTagger()
    # --------------------------------------
    # INTENT DETECTION
    # --------------------------------------

    def detect_intent(self, message):

        text = message.lower().strip()

        tagged_words = self.pos_tagger.tag_words(text)

        words = {word.lower() for word, tag in tagged_words}

    # Expense detection
        expense_verbs = {
            "spent", "spend", "paid", "bought", "purchased"
    }

        if (
            words.intersection(expense_verbs)
            or any(word in text for word in
               ("add expense", "record expense", "expense"))
    ):
            return "expense"

    # Income detection
        income_verbs = {
            "earned", "received", "collected"
    }

        if (
            words.intersection(income_verbs)
            or any(word in text for word in
               ("add income", "record income", "salary", "income"))
    ):
            return "income"

    # Balance
        if any(word in text for word in
            ("balance", "how much money", "available money")):
            return "balance"

    # Transaction history
        if any(word in text for word in
            ("recent", "last transactions", "show transactions","Show my recent transactions","Show my recent transaction","i need to know about transactions",
             "i need to know about transaction","show me my recent transactions","show me my recent transaction","show me my transaction history","show me my transaction",
             "show me my transactions","show me my transactions",
            "transaction history")):
            return "history"

    # Help
        if any(word in text for word in
            ("help", "what can you do")):
            return "help"

        if text in ("exit", "quit", "bye", "stop"):
            return "exit"

        return "unknown"
    # --------------------------------------
    # RESET
    # --------------------------------------

    def reset(self):

        self.state = "idle"
        self.data = {}

    # --------------------------------------
    # MAIN CHATBOT
    # --------------------------------------

    def run(self):

        print("\n========== EXPENSE TRACKER CHATBOT ==========")
        print("Chatbot: Hi! I can help you manage your money.")
        print("Chatbot: Type 'help' for commands or 'exit' to leave.")
        print("Chatbot: Type 'cancel' to cancel a transaction.")

        while True:

            message = input("\nYou: ").strip()

            # Handle sequential transaction first
            if self.state != "idle":

                if message.lower() == "cancel":
                    self.reset()
                    print("Chatbot: Transaction cancelled.")
                    continue

                self.handle_sequential_input(message)
                continue

            if not message:
                continue

            # Greeting detection
            greeting = self.greetings.detect_greeting(message)

            if greeting:
                print("Chatbot:", greeting)
                continue

            intent = self.detect_intent(message)

            if intent in ("expense", "income"):

                self.data = {
                    "type": "Expense" if intent == "expense" else "Income"
                }

                print(f"Chatbot: Let's record your {intent}.")

                amount = self.pos_tagger.extract_amount(message)

                if amount is not None:
                    self.data["amount"] = amount
                    print(f"Chatbot: Amount detected: ₹{amount}")
                    self.get_categories()
                else:
                    self.state = "get_amount"
                    print("Chatbot: Enter the amount:")
                continue

            if intent == "balance":
                self.show_balance()
            elif intent == "history":
                self.show_history()
            elif intent == "help":
                self.show_help()
            elif intent == "exit":
                print("Chatbot: Goodbye!")
                break
            else:
                print("Chatbot: I didn't understand that.")
                print("Chatbot: Type 'help' to see what I can do.")
    # --------------------------------------
    # SEQUENTIAL INPUT HANDLING
    # --------------------------------------

    def handle_sequential_input(self, message):

        # STEP 1: GET AMOUNT

        if self.state == "get_amount":

            try:
                amount = Decimal(message)

                if not amount.is_finite() or amount <= 0:
                    raise ValueError

                self.data["amount"] = amount

                self.get_categories()

            except (ValueError, InvalidOperation):

                print("Chatbot: Please enter a valid positive amount.")

        # STEP 2: GET CATEGORY

        elif self.state == "get_category":

            try:
                choice = int(message)

                categories = self.data["categories"]

                if choice < 1 or choice > len(categories):
                    raise ValueError

                self.data["category"] = categories[choice - 1]

                self.state = "get_description"

                print("Chatbot: Enter a description (or press Enter to skip):")

            except ValueError:

                print("Chatbot: Please select a valid category number.")

        # STEP 3: GET DESCRIPTION

        elif self.state == "get_description":

            self.data["description"] = message if message else "No description"

            self.state = "get_date"

            print("Chatbot: Enter the date (YYYY-MM-DD).")
            print("Chatbot: Press Enter to use today's date.")

        # STEP 4: GET DATE

        elif self.state == "get_date":

            try:

                transaction_date = (
                    date.fromisoformat(message) if message else date.today()
                )

                self.data["date"] = transaction_date

                self.get_accounts()

            except ValueError:

                print("Chatbot: Invalid date. Use YYYY-MM-DD.")

        # STEP 5: GET ACCOUNT

        elif self.state == "get_account":

            try:

                choice = int(message)
                accounts = self.data["accounts"]

                if choice < 1 or choice > len(accounts):
                    raise ValueError

                self.data["account_id"] = accounts[choice - 1][0]

                self.save_transaction()

            except ValueError:

                print("Chatbot: Please select a valid account number.")

    # --------------------------------------
    # FETCH CATEGORIES FROM MYSQL
    # --------------------------------------

    def get_categories(self):

        cursor = self.connection.cursor()

        try:

            cursor.execute("""
                SELECT category_name
                FROM categories
                WHERE category_type IN (%s, 'Both')
                ORDER BY category_name
            """, (self.data["type"],))

            categories = [row[0] for row in cursor.fetchall()]

            if not categories:

                print("Chatbot: No categories found. Please add categories first.")
                self.reset()
                return

            self.data["categories"] = categories

            print("\nChatbot: Select a category:")

            for index, category in enumerate(categories, start=1):
                print(f"{index}. {category}")

            self.state = "get_category"

        except Exception as error:

            print("Chatbot: Unable to retrieve categories:", error)
            self.reset()

        finally:
            cursor.close()

    # --------------------------------------
    # FETCH ACCOUNTS FROM MYSQL
    # --------------------------------------

    def get_accounts(self):

        cursor = self.connection.cursor()

        try:

            cursor.execute("""
                SELECT account_id, account_name, account_type
                FROM accounts
                ORDER BY account_name
            """)

            accounts = cursor.fetchall()

            if not accounts:

                print("Chatbot: No accounts found. Please add an account first.")
                self.reset()
                return

            self.data["accounts"] = accounts

            print("\nChatbot: Select an account:")

            for index, account in enumerate(accounts, start=1):
                print(f"{index}. {account[1]} ({account[2]})")

            self.state = "get_account"

        except Exception as error:

            print("Chatbot: Unable to retrieve accounts:", error)
            self.reset()

        finally:
            cursor.close()

    # --------------------------------------
    # SAVE TRANSACTION INTO MYSQL
    # --------------------------------------

    def save_transaction(self):

        cursor = self.connection.cursor()

        try:

            cursor.execute("""
                INSERT INTO transactions
                (
                    transaction_date,
                    transaction_type,
                    amount,
                    category,
                    description,
                    account_id
                )
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                self.data["date"],
                self.data["type"],
                self.data["amount"],
                self.data["category"],
                self.data["description"],
                self.data["account_id"]
            ))

            self.connection.commit()

            print("\nChatbot: Transaction saved successfully!")
            print("------------------------------------")
            print("Type       :", self.data["type"])
            print("Amount     : ₹", self.data["amount"])
            print("Category   :", self.data["category"])
            print("Description:", self.data["description"])
            print("Date       :", self.data["date"])
            print("------------------------------------")

        except Exception as error:

            self.connection.rollback()
            print("Chatbot: Unable to save transaction:", error)

        finally:

            cursor.close()
            self.reset()

    # --------------------------------------
    # SHOW ACCOUNT BALANCE
    # --------------------------------------

    def show_balance(self):

        cursor = self.connection.cursor()

        try:

            cursor.execute("""
                SELECT
                    a.account_name,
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
                    a.account_id,
                    a.account_name,
                    a.opening_balance
                ORDER BY a.account_name
            """)

            rows = cursor.fetchall()

            print("\n========== ACCOUNT BALANCE ==========")

            total_balance = Decimal("0")

            for account_name, balance in rows:

                balance = Decimal(str(balance))
                total_balance += balance

                print(f"{account_name}: ₹{balance:.2f}")

            print("-------------------------------------")
            print(f"Total Balance: ₹{total_balance:.2f}")

            if not rows:
                print("No accounts available.")

        except Exception as error:

            print("Chatbot: Unable to calculate balance:", error)

        finally:
            cursor.close()

    # --------------------------------------
    # SHOW RECENT TRANSACTIONS
    # --------------------------------------

    def show_history(self):

        cursor = self.connection.cursor()

        try:

            cursor.execute("""
                SELECT
                    transaction_date,
                    transaction_type,
                    amount,
                    category,
                    description
                FROM transactions
                ORDER BY transaction_date DESC
                LIMIT 10
            """)

            transactions = cursor.fetchall()

            print("\n========== RECENT TRANSACTIONS ==========")

            if not transactions:
                print("No transactions found.")
                return

            for transaction in transactions:

                print("\nDate       :", transaction[0])
                print("Type       :", transaction[1])
                print("Amount     : ₹", transaction[2])
                print("Category   :", transaction[3])
                print("Description:", transaction[4])
                print("-----------------------------------------")

        except Exception as error:

            print("Chatbot: Unable to retrieve history:", error)

        finally:
            cursor.close()

    # --------------------------------------
    # HELP
    # --------------------------------------

    def show_help(self):

        print("\n========== CHATBOT HELP ==========")
        print("You can type:")
        print("1. Add expense")
        print("2. Add income")
        print("3. Check balance")
        print("4. Show transactions")
        print("5. Help")
        print("6. Exit")
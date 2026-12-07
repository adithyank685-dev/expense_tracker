import unittest
from decimal import Decimal

from chatbot import ExpenseChatbot, POSTagger


class POSTaggerTests(unittest.TestCase):

    def setUp(self):
        self.tagger = POSTagger()

    def test_tag_words_returns_pairs(self):
        result = self.tagger.tag_words("I spent 500 rupees")

        self.assertTrue(result)
        self.assertTrue(all(isinstance(item, tuple) for item in result))

    def test_extract_plain_amount(self):
        amount = self.tagger.extract_amount(
            "I spent 500 rupees on food yesterday"
        )
        self.assertEqual(amount, Decimal("500"))

    def test_extract_comma_separated_amount(self):
        amount = self.tagger.extract_amount("Paid 5,000 rupees for rent")
        self.assertEqual(amount, Decimal("5000"))

    def test_extract_rupee_symbol_amount(self):
        amount = self.tagger.extract_amount("I bought groceries for ₹125.50")
        self.assertEqual(amount, Decimal("125.50"))

    def test_no_amount_returns_none(self):
        amount = self.tagger.extract_amount("I bought groceries yesterday")
        self.assertIsNone(amount)


class IntentTests(unittest.TestCase):

    def setUp(self):
        self.chatbot = ExpenseChatbot(connection=None)

    def test_expense_intent(self):
        self.assertEqual(
            self.chatbot.detect_intent("I spent 500 rupees on food"),
            "expense",
        )

    def test_income_intent(self):
        self.assertEqual(
            self.chatbot.detect_intent("I received my salary"),
            "income",
        )

    def test_balance_intent(self):
        self.assertEqual(
            self.chatbot.detect_intent("Check my account balance"),
            "balance",
        )

    def test_history_intent(self):
        self.assertEqual(
            self.chatbot.detect_intent("Show my recent transactions"),
            "history",
        )

    def test_help_intent(self):
        self.assertEqual(self.chatbot.detect_intent("What can you do?"), "help")

    def test_exit_intent(self):
        self.assertEqual(self.chatbot.detect_intent("exit"), "exit")

    def test_unknown_intent(self):
        self.assertEqual(self.chatbot.detect_intent("Tell me a joke"), "unknown")


if __name__ == "__main__":
    unittest.main(verbosity=2)
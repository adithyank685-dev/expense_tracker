# 💰 Personal Expense Tracker with NLP-Based Chatbot

An interactive **Personal Expense Tracker** developed using Python and MySQL, integrated with a rule-based chatbot powered by Natural Language Processing (NLP) and NLTK.

The application helps users manage their daily income and expenses, monitor account balances, track transactions, and interact with a chatbot to record financial activities using natural language.

## 🚀 Project Overview

Managing personal finances can be challenging when transactions are recorded manually. This project aims to simplify financial management through an interactive expense-tracking system with an NLP-based chatbot.

Users can enter messages such as:

- "I spent 500 rupees on food"
- "I received 10000 as salary"
- "Show my balance"
- "Show my recent transactions"

The chatbot processes the user's input, identifies the intent, extracts numerical amounts using POS tagging, and guides the user through a sequential conversation to complete transactions.

## ✨ Key Features

### 💵 Income & Expense Management
- Add and manage income transactions.
- Record daily expenses.
- Organize transactions by category.
- Track financial activities.

### 🏦 Account Management
- Manage multiple accounts.
- Track available balances.
- Calculate balances based on income and expenses.

### 🤖 NLP-Based Chatbot
- Interactive rule-based chatbot.
- Sequential conversation flow.
- Intent detection using keyword-based rules.
- Text tokenization using NLTK.
- Part-of-Speech (POS) tagging.
- Automatic numerical amount extraction.
- Guided category selection.
- Natural language transaction input.

### 📊 Financial Tracking
- View account balances.
- Check recent transaction history.
- Monitor income and expenses.
- Maintain transaction records using MySQL.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| MySQL | Database management |
| NLTK | Natural Language Processing |
| POS Tagging | Identifying grammatical word categories |
| OOP | Structured application development |
| SQL | Database operations |

## 🧠 How the Chatbot Works

The chatbot follows a sequential processing approach.

**Example conversation:**

```text
User: I spent 500 rupees on food

Chatbot: Let's record your expense.
Chatbot: Amount detected: ₹500

Chatbot: Please select a category:
1. Food
2. Travel
3. Shopping
4. Bills

User: 1

Chatbot: Please enter a description.

Chatbot: Please enter the transaction date.

Chatbot: Select your account.

Chatbot: Transaction saved successfully!
```

### Chatbot Processing Workflow

1. Receive natural language input.
2. Identify the user's intent.
3. Tokenize the input text.
4. Apply POS tagging.
5. Extract the numerical amount.
6. Ask for missing transaction details.
7. Save the transaction in the MySQL database.

## 📂 Project Structure

```text
Personal-Expense-Tracker/
│
├── chatbot.py
├── bot_test.py
├── main.py
├── advanced_features.py
│
├── chatbot/
│   ├── intent_detection.py
│   ├── text_preprocessing.py
│   └── response.py
│
└── README.md
```

*Note: Adjust the folder structure above to match your actual repository files.*

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/Personal-Expense-Tracker-NLP-Chatbot.git
```

### 2. Navigate to the Project Directory

```bash
cd Personal-Expense-Tracker-NLP-Chatbot
```

### 3. Install Required Libraries

```bash
pip install mysql-connector-python nltk
```

Install any other dependencies used by your project.

### 4. Configure MySQL

- Install and start MySQL.
- Create the `expense_tracker` database.
- Configure your database connection details in the Python application.
- Create the required tables for users, accounts, categories, and transactions using your project schema.

### 5. Download NLTK Resources

Run the following Python code once:

```python
import nltk

nltk.download('punkt')
nltk.download('punkt_tab')
nltk.download('averaged_perceptron_tagger_eng')
```

### 6. Run the Application

```bash
python main.py
```

## 🔮 Future Enhancements

- Automatic expense categorization using Machine Learning.
- Advanced NLP-based intent recognition.
- Voice-based expense recording.
- Interactive financial dashboards.
- Monthly and yearly expense reports.
- Spending pattern analysis.
- Improved chatbot responses.

## 🎯 Learning Outcomes

Through this project, I gained practical experience in:

- Python programming and Object-Oriented Programming.
- MySQL database connectivity and SQL queries.
- Natural Language Processing fundamentals.
- NLTK tokenization and POS tagging.
- Sequential chatbot development.
- Text processing and information extraction.
- Integrating NLP functionality into a real-world application.

## 👨‍💻 Author

**Adithyan K.**

BSc Artificial Intelligence & Machine Learning

Interested in Data Science, Machine Learning, Python Development, and Artificial Intelligence.

---

⭐ If you find this project interesting, feel free to explore the repository and share your feedback!

**Developed with Python, MySQL, and NLP.**

import mysql.connector

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="expense_tracker"
)

if connection.is_connected():
    print("MySQL connected successfully!")

connection.close()
import sqlite3

# Connect Database
conn = sqlite3.connect("customer.db")

cursor = conn.cursor()

# Create Users Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    email TEXT,
    password TEXT
)
""")

# Create Predictions Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    age INTEGER,
    income INTEGER,
    pages_visited INTEGER,
    time_spent INTEGER,
    cart_activity INTEGER,
    prediction TEXT,
    category TEXT
)
""")

conn.commit()
conn.close()

print("Database Created Successfully!")
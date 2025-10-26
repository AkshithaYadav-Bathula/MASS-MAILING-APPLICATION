import sqlite3

# Connect to the database
conn = sqlite3.connect('email_management.db')
cursor = conn.cursor()

# Check if the email exists
cursor.execute("SELECT * FROM users WHERE email = ?", ('akshithayadavbathula27@gmail.com',))
result = cursor.fetchone()

if result:
    print("User already exists:")
    print(f"ID: {result[0]}")
    print(f"Status: {result[1]}")
    print(f"Username: {result[2]}")
    print(f"Email: {result[3]}")
    print(f"Role: {result[5]}")
else:
    print("User does not exist in database")

conn.close()
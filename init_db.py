from database import Database

print("Initializing database...")
db = Database()
print("Database initialized successfully!")
print(f"Database file created: {db.db_name}")

# Verify tables were created
import sqlite3
conn = sqlite3.connect('email_management.db')
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

print("\nTables created:")
for table in tables:
    print(f"  - {table[0]}")

conn.close()
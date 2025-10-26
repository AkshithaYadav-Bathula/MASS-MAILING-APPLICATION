import sqlite3

email = "akshithayadavbathula27@gmail.com"

conn = sqlite3.connect('email_management.db')
cursor = conn.cursor()

# Delete from Gmail credentials
cursor.execute("DELETE FROM oauth_credentials_for_gmail WHERE email = ?", (email,))
conn.commit()

print(f"✅ Deleted Gmail credentials for: {email}")
print(f"   Rows deleted: {cursor.rowcount}")

conn.close()
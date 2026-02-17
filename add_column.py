import sqlite3

# connect to your database file
conn = sqlite3.connect('school.db')
c = conn.cursor()

# add the missing column 'uploaded_by'
try:
    c.execute("ALTER TABLE results ADD COLUMN uploaded_by TEXT")
    print("✅ Column 'uploaded_by' added successfully.")
except sqlite3.OperationalError:
    print("⚠️ Column already exists or couldn't be added.")

conn.commit()
conn.close()

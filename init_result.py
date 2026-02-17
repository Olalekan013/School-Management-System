import sqlite3

conn = sqlite3.connect('school.db')
c = conn.cursor()

# Create the results table if it doesn't exist
c.execute('''CREATE TABLE IF NOT EXISTS results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT NOT NULL,
    subject TEXT NOT NULL,
    score INTEGER NOT NULL,
    uploaded_by TEXT NOT NULL
)''')

conn.commit()
conn.close()

print("✅ Results table ready")

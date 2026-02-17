from flask import Flask, render_template, request, redirect, url_for, session, g
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key'

DATABASE = 'school_portal.db'


# ---------------- DATABASE SETUP ----------------
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        cur = db.cursor()

        # Drop existing tables to start fresh
        cur.execute("DROP TABLE IF EXISTS users")
        cur.execute("DROP TABLE IF EXISTS results")

        # Create tables
        cur.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        password TEXT NOT NULL,
                        role TEXT NOT NULL)''')

        cur.execute('''CREATE TABLE IF NOT EXISTS results (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        student_name TEXT NOT NULL,
                        subject TEXT NOT NULL,
                        score INTEGER NOT NULL,
                        uploaded_by TEXT NOT NULL)''')

        # Add a default admin, teacher, and student
        users = [
            ('admin', 'admin123', 'admin'),
            ('teacher1', 'teach123', 'teacher'),
            ('student1', 'stud123', 'student')
        ]
        cur.executemany("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", users)
        db.commit()

# Initialize the database on startup
init_db()


# ---------------- ROUTES ----------------
@app.route('/')
def index():
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']

        db = get_db()
        cur = db.cursor()
        try:
            cur.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                        (username, password, role))
            db.commit()
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            return render_template('register.html', error="Username already exists!")
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session['username'] = user[1]
            session['role'] = user[3]

            if user[3] == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user[3] == 'teacher':
                return redirect(url_for('teacher_dashboard'))
            elif user[3] == 'student':
                return redirect(url_for('student_dashboard'))
        else:
            return render_template('login.html', error="Invalid username or password")
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ---------------- ADMIN ----------------
@app.route('/admin_dashboard')
def admin_dashboard():
    if 'username' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("SELECT id, username, role FROM users")
    users = c.fetchall()
    conn.close()

    return render_template('admin_dashboard.html', username=session['username'], users=users)


@app.route('/delete_user/<int:user_id>')
def delete_user(user_id):
    if 'username' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit()
    conn.close()

    return redirect(url_for('admin_dashboard'))


@app.route('/view_all_results')
def view_all_results():
    if 'username' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("SELECT id, student_name, subject, score, uploaded_by FROM results")
    results = c.fetchall()
    conn.close()

    return render_template('view_all_results.html', username=session['username'], results=results)


# ---------------- TEACHER ----------------
@app.route('/teacher_dashboard')
def teacher_dashboard():
    if 'username' in session and session['role'] == 'teacher':
        return render_template('teacher_dashboard.html', username=session['username'])
    return redirect(url_for('login'))


@app.route('/upload_result', methods=['GET', 'POST'])
def upload_result():
    if 'username' in session and session['role'] == 'teacher':
        if request.method == 'POST':
            student_name = request.form['student_name']
            subject = request.form['subject']
            score = request.form['score']
            uploaded_by = session['username']

            db = get_db()
            cur = db.cursor()
            cur.execute("INSERT INTO results (student_name, subject, score, uploaded_by) VALUES (?, ?, ?, ?)",
                        (student_name, subject, score, uploaded_by))
            db.commit()
            return render_template('upload_result.html', success="Result uploaded successfully!")
        return render_template('upload_result.html')
    return redirect(url_for('login'))


# ---------------- STUDENT ----------------
@app.route('/student_dashboard')
def student_dashboard():
    if 'username' in session and session['role'] == 'student':
        return render_template('student_dashboard.html', username=session['username'])
    return redirect(url_for('login'))


@app.route('/view_result')
def view_result():
    if 'username' in session and session['role'] == 'student':
        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT subject, score, uploaded_by FROM results WHERE student_name=?", (session['username'],))
        results = cur.fetchall()
        return render_template('view_result.html', username=session['username'], results=results)
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)

from flask import Flask, render_template, request, redirect, session, flash # type: ignore
from werkzeug.security import generate_password_hash, check_password_hash # type: ignore
import sqlite3

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Change this to a strong secret key in production


# Database connection helper
def get_db_connection():
    conn = sqlite3.connect('users.db')
    conn.row_factory = sqlite3.Row
    return conn


# Create the users table if it doesn't exist
def create_users_table():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


# Call this on startup to ensure the table exists
create_users_table()


# Home route
@app.route('/')
def home():
    if 'username' in session:
        return f"Welcome, {session['username']}! <a href='/logout'>Logout</a>"
    return "You are not logged in. <a href='/login'>Login</a> | <a href='/register'>Register</a>"


# Register route
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        try:
            conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed_password))
            conn.commit()
            flash('Registration successful! Please log in.')
            return redirect('/login')
        except sqlite3.IntegrityError:
            flash('Username already exists.')
            return redirect('/register')
        finally:
            conn.close()

    return render_template('register.html')


# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        conn.close()

        if user and check_password_hash(user['password'], password):
            session['username'] = user['username']
            return redirect("https://shahil-05.github.io/Myportfolio/")

        else:
            flash('Invalid username or password.')
            return redirect('/login')

    return render_template('login.html')


# Logout route
@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect('/')


# Start the Flask application
if __name__ == '__main__':
    app.run(debug=True)



from flask import Flask, render_template, request, redirect, session
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'helpdesk-secret-key-change-later'

DATABASE = os.environ.get('DATABASE_PATH', 'database.db')


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'User'
        )
    ''')
    conn.commit()
    conn.close()


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        conn = get_db()

        try:
            hashed_password = generate_password_hash(password)

            conn.execute(
                'INSERT INTO users (username, email, password) VALUES (?, ?, ?)',
                (username, email, hashed_password)
            )

            conn.commit()
            return redirect('/login')

        except sqlite3.IntegrityError:
            return render_template(
                'signup.html',
                error='Username or email already exists.'
            )

        finally:
            conn.close()

    return render_template('signup.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = get_db()

        user = conn.execute(
            'SELECT * FROM users WHERE email = ?', (email,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']

            return redirect('/')

        return render_template(
            'login.html',
            error='Invalid email or password.'
        )

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


@app.route('/')
def home():
    if 'user_id' not in session:
        return redirect('/login')

    search = request.args.get('search', '')

    conn = get_db()

    if search:
        tickets = conn.execute(
            'SELECT * FROM tickets WHERE title LIKE ? OR description LIKE ?',
            ('%' + search + '%', '%' + search + '%')
        ).fetchall()
    else:
        tickets = conn.execute(
            'SELECT * FROM tickets'
        ).fetchall()

    conn.close()

    return render_template(
        'index.html',
        tickets=tickets,
        search=search
    )


@app.route('/create', methods=['POST'])
def create_ticket():
    if 'user_id' not in session:
        return redirect('/login')

    title = request.form.get('title')
    description = request.form.get('description')
    priority = request.form.get('priority', 'Medium')

    if priority not in ['High', 'Medium', 'Low']:
        priority = 'Medium'

    if title and description:
        conn = get_db()

        conn.execute(
            'INSERT INTO tickets (title, description, priority) VALUES (?, ?, ?)',
            (title, description, priority)
        )

        conn.commit()
        conn.close()

    return redirect('/')


@app.route('/update/<int:id>', methods=['POST'])
def update_ticket(id):
    if 'user_id' not in session:
        return redirect('/login')

    if session.get('role') not in ['Admin', 'Agent', 'User']:
        return redirect('/')

    new_status = request.form.get('status')

    if new_status not in ['Open', 'In Progress', 'Resolved']:
        return redirect('/')

    conn = get_db()

    conn.execute(
        'UPDATE tickets SET status = ? WHERE id = ?',
        (new_status, id)
    )

    conn.commit()
    conn.close()

    return redirect('/')


@app.route('/delete/<int:id>', methods=['POST'])
def delete_ticket(id):
    if 'user_id' not in session:
        return redirect('/login')

    if session.get('role') != 'Admin':
        return redirect('/')

    conn = get_db()

    conn.execute(
        'DELETE FROM tickets WHERE id = ?', (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/')


@app.route('/admin/users')
def manage_users():
    if 'user_id' not in session or session.get('role') != 'Admin':
        return redirect('/')

    conn = get_db()

    users = conn.execute(
        'SELECT id, username, email, role FROM users'
    ).fetchall()

    conn.close()

    return render_template('users.html', users=users)


@app.route('/admin/update-role/<int:user_id>', methods=['POST'])
def update_role(user_id):
    if 'user_id' not in session or session.get('role') != 'Admin':
        return redirect('/')

    new_role = request.form.get('role')

    if new_role not in ['Admin', 'Agent', 'User']:
        return redirect('/admin/users')

    if user_id == session['user_id']:
        return redirect('/admin/users')

    conn = get_db()

    conn.execute(
        'UPDATE users SET role = ? WHERE id = ?',
        (new_role, user_id)
    )

    conn.commit()
    conn.close()

    return redirect('/admin/users')


if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)

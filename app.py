
from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def home():
    search = request.args.get('search', '')
    conn = get_db()

    if search:
        tickets = conn.execute(
            'SELECT * FROM tickets WHERE title LIKE ? OR description LIKE ?',
            ('%' + search + '%', '%' + search + '%')
        ).fetchall()
    else:
        tickets = conn.execute('SELECT * FROM tickets').fetchall()

    conn.close()
    return render_template('index.html', tickets=tickets, search=search)

@app.route('/create', methods=['POST'])
def create_ticket():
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
    new_status = request.form.get('status')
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
    conn = get_db()
    conn.execute('DELETE FROM tickets WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect('/')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

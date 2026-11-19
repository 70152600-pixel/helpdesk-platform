from flask import Flask, render_template, request, redirect

app = Flask(__name__)

tickets = []
ticket_id = 1

@app.route('/')
def home():
    return render_template('index.html', tickets=tickets)

@app.route('/create', methods=['POST'])
def create_ticket():
    global ticket_id

    title = request.form.get('title')
    description = request.form.get('description')

    if title and description:
        tickets.append({
            'id': ticket_id,
            'title': title,
            'description': description,
            'status': 'Open'
        })
        ticket_id += 1

    return redirect('/')

@app.route('/update/<int:id>', methods=['POST'])
def update_ticket(id):
    new_status = request.form.get('status')

    for ticket in tickets:
        if ticket['id'] == id:
            ticket['status'] = new_status
            break

    return redirect('/')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

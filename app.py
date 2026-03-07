from flask import Flask, render_template, request, redirect, session, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

# Create database and table
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            message TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def home():
    return render_template("index.html")

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO contacts (name, email, message) VALUES (?, ?, ?)",
                       (name, email, message))
        conn.commit()
        conn.close()

        return "Message saved successfully!"

    return render_template("contact.html")

@app.route('/admin')
def admin():
    if 'user' not in session:
        return redirect('/login')

    search = request.args.get('search')

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if search:
        cursor.execute("SELECT * FROM contacts WHERE name LIKE ? OR email LIKE ?",
                       ('%'+search+'%', '%'+search+'%'))
    else:
        cursor.execute("SELECT * FROM contacts")

    data = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) FROM contacts")
    count = cursor.fetchone()[0]

    conn.close()

    return render_template("admin.html", data=data, count=count)

# 🔐 LOGIN ROUTE (MOVED UP)
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "1234":
            session['user'] = username
            return redirect('/admin')
        else:
            return "Invalid Credentials!"

    return render_template("login.html")

# 🔓 LOGOUT ROUTE
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

@app.route('/delete/<int:id>')
def delete(id):

    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM contacts WHERE id=?", (id,))

    conn.commit()
    conn.close()

    flash("Message deleted successfully!")
    return redirect('/admin')

# 🚀 ALWAYS KEEP THIS AT VERY BOTTOM
if __name__ == '__main__':
    app.run(debug=True)
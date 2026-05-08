from flask import Flask, request, render_template, redirect, session
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
import config


app = Flask(__name__)
app.config.from_object(config)
app.secret_key = config.SECRET_KEY

mysql = MySQL(app)


@app.route('/')
def home():
    cur = mysql.connection.cursor()
    cur.execute("SELECT 1")
    return "Database Connected Successfully"


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])

        cur = mysql.connection.cursor()

        cur.execute(
            "INSERT INTO users(username, email, password) VALUES(%s, %s, %s)",
            (username, email, password)
        )

        mysql.connection.commit()

        return "Registration Successful"

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s", [email])

        user = cur.fetchone()

        if user and check_password_hash(user[3], password):
            session['user_id'] = user[0]
            return redirect('/dashboard')

        return "Invalid Login"

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')

    cur = mysql.connection.cursor()

    cur.execute("SELECT * FROM jobs WHERE user_id=%s", [session['user_id']])
    jobs = cur.fetchall()

    cur.execute(
        "SELECT COUNT(*) FROM jobs WHERE user_id=%s AND status='Applied'",
        [session['user_id']]
    )
    applied = cur.fetchone()[0]

    cur.execute(
        "SELECT COUNT(*) FROM jobs WHERE user_id=%s AND status='Interview'",
        [session['user_id']]
    )
    interview = cur.fetchone()[0]

    cur.execute(
        "SELECT COUNT(*) FROM jobs WHERE user_id=%s AND status='Rejected'",
        [session['user_id']]
    )
    rejected = cur.fetchone()[0]

    cur.execute(
        "SELECT COUNT(*) FROM jobs WHERE user_id=%s AND status='Selected'",
        [session['user_id']]
    )
    selected = cur.fetchone()[0]

    return render_template(
        'dashboard.html',
        jobs=jobs,
        applied=applied,
        interview=interview,
        rejected=rejected,
        selected=selected
    )

@app.route('/add-job', methods=['GET', 'POST'])
def add_job():
    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':
        company = request.form['company']
        role = request.form['role']
        status = request.form['status']

        cur = mysql.connection.cursor()

        cur.execute(
            "INSERT INTO jobs(user_id, company, role, status) VALUES(%s, %s, %s, %s)",
            (session['user_id'], company, role, status)
        )

        mysql.connection.commit()

        return redirect('/dashboard')

    return render_template('add_job.html')

@app.route('/delete/<int:id>')
def delete_job(id):
    if 'user_id' not in session:
        return redirect('/login')

    cur = mysql.connection.cursor()

    cur.execute("DELETE FROM jobs WHERE id=%s", [id])

    mysql.connection.commit()

    return redirect('/dashboard')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_job(id):
    if 'user_id' not in session:
        return redirect('/login')

    cur = mysql.connection.cursor()

    if request.method == 'POST':
        status = request.form['status']

        cur.execute(
            "UPDATE jobs SET status=%s WHERE id=%s",
            (status, id)
        )

        mysql.connection.commit()

        return redirect('/dashboard')

    cur.execute("SELECT * FROM jobs WHERE id=%s", [id])

    job = cur.fetchone()

    return render_template('edit_job.html', job=job)

@app.route('/search')
def search():
    if 'user_id' not in session:
        return redirect('/login')

    term = request.args.get('q')

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM jobs WHERE user_id=%s AND company LIKE %s",
        (session['user_id'], '%' + term + '%')
    )

    jobs = cur.fetchall()

    return render_template('dashboard.html', jobs=jobs)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


if __name__ == '__main__':
    app.run(debug=True)
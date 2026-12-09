
from flask import Flask, render_template_string, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)

def create_database():
    conn = sqlite3.connect("visitors.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS visitors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            mobile TEXT,
            flat_number TEXT,
            otp TEXT,
            entry_time TEXT,
            exit_time TEXT
        )
    """)

    columns = [col[1] for col in cursor.execute(
        "PRAGMA table_info(visitors)"
    ).fetchall()]

    if "status" not in columns:
        cursor.execute(
            "ALTER TABLE visitors ADD COLUMN status TEXT DEFAULT 'Pending'"
        )

    conn.commit()
    conn.close()

create_database()

@app.route("/", methods=["GET", "POST"])
def home():
    message = ""

    if request.method == "POST":
        name = request.form["name"]
        mobile = request.form["mobile"]
        flat = request.form["flat"]
        otp = request.form["otp"]

        if otp != "123456":
            message = "Invalid OTP!"
        else:
            conn = sqlite3.connect("visitors.db")
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO visitors
                (name, mobile, flat_number, otp, status)
                VALUES (?, ?, ?, ?, 'Pending')
            """, (name, mobile, flat, otp))

            conn.commit()
            conn.close()

            message = "Request sent! Waiting for resident approval."

    return render_template_string("""
        <h1>Smart Visitor Management System</h1>

        <form method="POST">
            <input name="name" placeholder="Visitor Name" required><br><br>
            <input name="mobile" placeholder="Mobile Number" required><br><br>
            <input name="flat" placeholder="Flat Number" required><br><br>
            <input name="otp" placeholder="Enter OTP" maxlength="6" required><br><br>
            <button type="submit">Verify OTP & Submit</button>
        </form>

        <h3>{{ message }}</h3>
        <p>Demo OTP: 123456</p>
        <a href="/history">View Visitor History</a>
    """, message=message)
@app.route("/dashboard")

@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect("visitors.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM visitors")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM visitors WHERE status='Pending'")
    pending = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM visitors WHERE status='Approved'")
    approved = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM visitors WHERE status='Rejected'")
    rejected = cursor.fetchone()[0]

    conn.close()

    return render_template_string("""
    <html>
    <head>
        <title>Admin Dashboard</title>
        <style>
            body {
                font-family: Arial;
                background: #f1f5f9;
                margin: 0;
                padding: 30px;
            }
            h1 {
                text-align: center;
                color: #123456;
            }
            .cards {
                display: flex;
                justify-content: center;
                flex-wrap: wrap;
                gap: 20px;
                margin-top: 40px;
            }
            .card {
                background: white;
                padding: 30px;
                width: 180px;
                text-align: center;
                border-radius: 12px;
                box-shadow: 0 3px 12px #ccc;
            }
            .card h2 {
                font-size: 32px;
                color: #2563eb;
            }
            .links {
                text-align: center;
                margin-top: 35px;
            }
            a {
                background: #2563eb;
                color: white;
                padding: 12px 20px;
                margin: 8px;
                text-decoration: none;
                border-radius: 6px;
            }
        </style>
    </head>
    <body>
        <h1>Smart Visitor Management Dashboard</h1>

        <div class="cards">
            <div class="card">
                <h3>Total Visitors</h3>
                <h2>{{ total }}</h2>
            </div>
            <div class="card">
                <h3>Pending</h3>
                <h2>{{ pending }}</h2>
            </div>
            <div class="card">
                <h3>Approved</h3>
                <h2>{{ approved }}</h2>
            </div>
            <div class="card">
                <h3>Rejected</h3>
                <h2>{{ rejected }}</h2>
            </div>
        </div>

        <div class="links">
            <a href="/history">Visitor History</a>
            <a href="/">Home</a>
        </div>
    </body>
    </html>
    """, total=total, pending=pending,
         approved=approved, rejected=rejected)


@app.route("/history")
def history():
    conn = sqlite3.connect("visitors.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM visitors ORDER BY id DESC")
    visitors = cursor.fetchall()
    conn.close()

    return render_template_string("""
    <html>
    <head>
        <title>Visitor History</title>
        <style>
            body {
                font-family: Arial;
                background: #f1f5f9;
                padding: 30px;
            }
            h1 {
                text-align: center;
                color: #123456;
            }
            .visitor {
                background: white;
                padding: 20px;
                margin: 15px auto;
                max-width: 750px;
                border-radius: 10px;
                box-shadow: 0 3px 10px #ccc;
            }
            .status {
                font-weight: bold;
                color: #2563eb;
            }
            a {
                display: inline-block;
                padding: 10px 15px;
                margin: 5px;
                background: #2563eb;
                color: white;
                text-decoration: none;
                border-radius: 5px;
            }
            .reject {
                background: #dc2626;
            }
        </style>
    </head>
    <body>
        <h1>Visitor History</h1>

        {% for visitor in visitors %}
        <div class="visitor">
            <h3>{{ visitor[1] }}</h3>
            <p>Mobile: {{ visitor[2] }}</p>
            <p>Flat Number: {{ visitor[3] }}</p>
            <p class="status">Status: {{ visitor[7] or 'Pending' }}</p>
            <p>Entry Time: {{ visitor[5] or 'Not Entered' }}</p>
            <p>Exit Time: {{ visitor[6] or 'Not Exited' }}</p>

            {% if visitor[7] == 'Pending' or not visitor[7] %}
                <a href="/approve/{{ visitor[0] }}">Approve</a>
                <a class="reject" href="/reject/{{ visitor[0] }}">Reject</a>
            {% elif visitor[7] == 'Approved' and not visitor[6] %}
                <a href="/exit/{{ visitor[0] }}">Mark Exit</a>
            {% endif %}
        </div>
        {% endfor %}

        <center>
            <a href="/dashboard">Dashboard</a>
            <a href="/">Home</a>
        </center>
    </body>
    </html>
    """, visitors=visitors)

@app.route("/approve/<int:visitor_id>")
def approve(visitor_id):
    conn = sqlite3.connect("visitors.db")
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE visitors SET status='Approved', entry_time=?
        WHERE id=? AND status='Pending'
    """, (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), visitor_id))
    conn.commit()
    conn.close()
    return redirect("/history")


@app.route("/reject/<int:visitor_id>")
def reject(visitor_id):
    conn = sqlite3.connect("visitors.db")
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE visitors SET status='Rejected'
        WHERE id=? AND status='Pending'
    """, (visitor_id,))
    conn.commit()
    conn.close()
    return redirect("/history")


@app.route("/exit/<int:visitor_id>")
def mark_exit(visitor_id):
    conn = sqlite3.connect("visitors.db")
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE visitors SET exit_time=?
        WHERE id=? AND status='Approved' AND exit_time IS NULL
    """, (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), visitor_id))
    conn.commit()
    conn.close()
    return redirect("/history")


if __name__ == "__main__":
    app.run(debug=True)


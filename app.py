
import os
import sqlite3
import uuid
import qrcode

from datetime import datetime
from flask import (
    Flask, request, redirect, session,
    url_for, render_template_string, jsonify,
    flash, get_flashed_messages
)
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "visitor_management_demo_key"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app.config["UPLOAD_FOLDER"] = os.path.join(BASE_DIR, "static", "uploads")
app.config["QR_FOLDER"] = os.path.join(BASE_DIR, "static", "qr")

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
os.makedirs(app.config["QR_FOLDER"], exist_ok=True)

DB_NAME = os.path.join(BASE_DIR, "visitors.db")

OTP = "123456"
OWNER_OTP = "654321"

REGISTERED_FLATS = ["101", "102", "103", "104"]

OWNERS = [
    ("101", "Komal Salunke", "DEMO-101"),
    ("102", "Pranay Pawar", "DEMO-102"),
    ("103", "Shambhu Patil", "DEMO-103"),
    ("104", "Nihir Pawar", "DEMO-104")
]


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def create_database():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS visitors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            mobile TEXT,
            flat_number TEXT,
            otp TEXT,
            entry_time TEXT,
            exit_time TEXT,
            status TEXT DEFAULT 'Pending',
            photo TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS owners (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            flat_number TEXT UNIQUE,
            name TEXT,
            mobile TEXT
        )
    """)

    cursor.execute("PRAGMA table_info(visitors)")
    columns = [column["name"] for column in cursor.fetchall()]

    if "status" not in columns:
        cursor.execute("""
            ALTER TABLE visitors
            ADD COLUMN status TEXT DEFAULT 'Pending'
        """)

    if "photo" not in columns:
        cursor.execute("""
            ALTER TABLE visitors
            ADD COLUMN photo TEXT
        """)

    for owner in OWNERS:
        cursor.execute("""
            INSERT INTO owners (flat_number, name, mobile)
            VALUES (?, ?, ?)
            ON CONFLICT(flat_number)
            DO UPDATE SET
                name=excluded.name,
                mobile=excluded.mobile
        """, owner)

    conn.commit()
    conn.close()


def page(title, content):
    messages = get_flashed_messages()
    message_html = ""

    for message in messages:
        message_html += f'<div class="message">{message}</div>'

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>{{ title }} | Smart Visitor Management</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">

        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">

        <style>
            * {
                box-sizing: border-box;
            }

            body {
                font-family: 'Inter', Arial, sans-serif;
                background: #f3f3f7;
                color: #292938;
                margin: 0;
                padding: 25px;
            }

            .container {
                max-width: 1150px;
                margin: 20px auto;
                background: #ffffff;
                padding: 30px;
                border-radius: 18px;
                box-shadow: 0 8px 30px rgba(30, 25, 50, 0.07);
            }

            h1 {
                color: #242432;
                font-size: 28px;
                font-weight: 800;
                margin: 0 0 20px;
            }

            h2 {
                color: #343044;
                font-size: 23px;
                margin: 25px 0 18px;
            }

            p {
                color: #777687;
                line-height: 1.7;
            }

            .nav {
                background: #20212b;
                padding: 12px;
                border-radius: 12px;
                display: flex;
                flex-wrap: wrap;
                gap: 7px;
            }

            .nav a {
                color: #e9e8f1;
                text-decoration: none;
                padding: 11px 13px;
                border-radius: 8px;
                font-size: 13px;
                font-weight: 600;
                transition: 0.2s;
            }

            .nav a:hover {
                background: #7956d8;
                color: white;
            }

            hr {
                border: 0;
                border-top: 1px solid #eeeeF3;
                margin: 22px 0;
            }

            input, select {
                width: 100%;
                padding: 13px 14px;
                margin: 8px 0 16px;
                border: 1px solid #dedee8;
                border-radius: 9px;
                background: #fafafd;
                color: #292938;
                font-size: 14px;
                font-family: inherit;
            }

            input:focus, select:focus {
                outline: none;
                border-color: #7956d8;
                box-shadow: 0 0 0 3px rgba(121, 86, 216, 0.12);
            }

            label {
                font-size: 14px;
                font-weight: 600;
                color: #454457;
            }

            button, .btn {
                display: inline-block;
                background: #7956d8;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 11px 17px;
                font-size: 13px;
                font-weight: 700;
                text-decoration: none;
                cursor: pointer;
                margin: 4px;
                transition: 0.2s;
            }

            button:hover, .btn:hover {
                background: #6241bd;
                transform: translateY(-1px);
            }

            .danger {
                background: #dc4c59;
            }

            .danger:hover {
                background: #bb3542;
            }

            .warning {
                background: #d99122;
            }

            .warning:hover {
                background: #b77916;
            }

            .card {
                background: #ffffff;
                border: 1px solid #e8e7ef;
                border-left: 4px solid #7956d8;
                border-radius: 12px;
                padding: 20px;
                margin: 16px 0;
                line-height: 1.9;
                box-shadow: 0 3px 12px rgba(35, 30, 55, 0.04);
            }

            .message {
                background: #eee9ff;
                color: #5536a5;
                padding: 14px 17px;
                border-radius: 9px;
                margin: 15px 0;
                font-weight: 600;
                border-left: 4px solid #7956d8;
            }

            img {
                max-width: 120px;
                border-radius: 9px;
                margin: 10px 0;
            }

            form.inline {
                display: inline;
            }

            form.inline button {
                width: auto;
            }

            form:not(.inline) {
                max-width: 650px;
            }

            @media (max-width: 650px) {
                body {
                    padding: 8px;
                }

                .container {
                    padding: 17px;
                    margin: 8px auto;
                }

                h1 {
                    font-size: 22px;
                }

                h2 {
                    font-size: 20px;
                }

                .nav {
                    gap: 4px;
                }

                .nav a {
                    font-size: 11px;
                    padding: 9px;
                }

                .card {
                    padding: 14px;
                }
            }
        </style>
    </head>

    <body>
        <div class="container">

            <h1>Smart Visitor Management System</h1>

            <div class="nav">
                <a href="/">Home</a>
                <a href="/register">Visitor Registration</a>
                <a href="/history">History</a>
                <a href="/search">Search</a>
                <a href="/dashboard">Admin Dashboard</a>
                <a href="/owner-login">Owner Login</a>
                <a href="/scan-qr">QR Scanner</a>
            </div>

            <hr>

            {{ message_html|safe }}
            {{ content|safe }}

        </div>
    </body>
    </html>
    """, title=title, content=content, message_html=message_html)


@app.route("/")
def home():
    return page("Home", """
        <h2>Welcome to Smart Visitor Management</h2>
        <p>Manage visitor registration, approvals and entry-exit records easily.</p>

        <a class="btn" href="/register">+ Register New Visitor</a>
        <a class="btn" href="/history">Visitor History</a>
        <a class="btn" href="/scan-qr">Open QR Scanner</a>
    """)


@app.route("/register", methods=["GET", "POST"])
def register():
    message = ""

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        mobile = request.form.get("mobile", "").strip()
        flat = request.form.get("flat_number", "").strip()
        otp = request.form.get("otp", "").strip()

        photo = request.files.get("photo")
        photo_name = None

        if not name or not mobile or not flat:
            message = "Please fill all required details."

        elif flat not in REGISTERED_FLATS:
            message = "Invalid flat number."

        elif otp != OTP:
            message = "Incorrect OTP. Demo OTP is 123456."

        else:
            if photo and photo.filename:
                extension = os.path.splitext(
                    secure_filename(photo.filename)
                )[1].lower()

                if extension not in [".jpg", ".jpeg", ".png"]:
                    return page("Registration", """
                        <h2>Invalid Photo</h2>
                        <p>Only JPG, JPEG and PNG photos are allowed.</p>
                        <a class="btn" href="/register">Go Back</a>
                    """)

                photo_name = str(uuid.uuid4()) + extension

                photo.save(
                    os.path.join(
                        app.config["UPLOAD_FOLDER"],
                        photo_name
                    )
                )

            conn = get_db()

            conn.execute("""
                INSERT INTO visitors
                (name, mobile, flat_number, otp, status, photo)
                VALUES (?, ?, ?, ?, 'Pending', ?)
            """, (name, mobile, flat, otp, photo_name))

            conn.commit()
            conn.close()

            flash("Visitor registration successful! Waiting for approval.")
            return redirect("/")

    return page("Visitor Registration", f"""
        <h2>Visitor Registration</h2>
        <p>{message}</p>

        <form method="POST" enctype="multipart/form-data">
            <label>Visitor Name</label>
            <input name="name" placeholder="Enter visitor name" required>

            <label>Mobile Number</label>
            <input name="mobile" placeholder="Enter mobile number" required>

            <label>Flat Number</label>
            <select name="flat_number" required>
                <option value="">Select Flat</option>
                <option>101</option>
                <option>102</option>
                <option>103</option>
                <option>104</option>
            </select>

            <label>OTP Verification</label>
            <input name="otp" placeholder="Enter OTP (123456)" required>

            <label>Visitor Photo</label>
            <input type="file" name="photo" accept=".jpg,.jpeg,.png">

            <button type="submit">Register Visitor</button>
        </form>
    """)


@app.route("/history")
def history():
    conn = get_db()

    visitors = conn.execute("""
        SELECT * FROM visitors ORDER BY id DESC
    """).fetchall()

    conn.close()

    content = "<h2>Visitor History</h2>"

    for v in visitors:
        photo = ""

        if v["photo"]:
            photo = f'<img src="/static/uploads/{v["photo"]}">'

        content += f"""
        <div class="card">
            <b>Visitor ID:</b> {v['id']}<br>
            <b>Name:</b> {v['name']}<br>
            <b>Mobile:</b> {v['mobile']}<br>
            <b>Flat:</b> {v['flat_number']}<br>
            <b>Status:</b> {v['status']}<br>
            <b>Entry:</b> {v['entry_time'] or 'Not entered'}<br>
            <b>Exit:</b> {v['exit_time'] or 'Not exited'}<br>
            {photo}<br>
            <a class="btn" href="/visitor-qr/{v['id']}">Generate QR</a>
        </div>
        """

    return page("History", content)


@app.route("/dashboard")
def dashboard():
    conn = get_db()

    total = conn.execute(
        "SELECT COUNT(*) FROM visitors"
    ).fetchone()[0]

    pending = conn.execute(
        "SELECT COUNT(*) FROM visitors WHERE status='Pending'"
    ).fetchone()[0]

    approved = conn.execute(
        "SELECT COUNT(*) FROM visitors WHERE status='Approved'"
    ).fetchone()[0]

    rejected = conn.execute(
        "SELECT COUNT(*) FROM visitors WHERE status='Rejected'"
    ).fetchone()[0]

    visitors = conn.execute("""
        SELECT * FROM visitors ORDER BY id DESC
    """).fetchall()

    conn.close()

    content = f"""
        <h2>Admin Dashboard</h2>

        <div class="card">
            <b>Total Visitors:</b> {total}<br>
            <b>Pending:</b> {pending}<br>
            <b>Approved:</b> {approved}<br>
            <b>Rejected:</b> {rejected}
        </div>
    """

    for v in visitors:
        content += f"""
        <div class="card">
            <b>{v['name']}</b><br>
            Mobile: {v['mobile']}<br>
            Flat: {v['flat_number']}<br>
            Status: <b>{v['status']}</b><br>
            Entry: {v['entry_time'] or 'Not entered'}<br>
            Exit: {v['exit_time'] or 'Not exited'}<br>

            <form class="inline" method="POST" action="/approve/{v['id']}">
                <button type="submit">Approve</button>
            </form>

            <form class="inline" method="POST" action="/reject/{v['id']}">
                <button class="danger" type="submit">Reject</button>
            </form>

            <a class="btn warning" href="/exit/{v['id']}">Mark Exit</a>
            <a class="btn" href="/visitor-qr/{v['id']}">QR Code</a>
        </div>
        """

    return page("Admin Dashboard", content)


@app.route("/approve/<int:visitor_id>", methods=["POST"])
def approve(visitor_id):
    conn = get_db()

    cursor = conn.execute("""
        UPDATE visitors
        SET status='Approved'
        WHERE id=?
    """, (visitor_id,))

    conn.commit()
    updated = cursor.rowcount
    conn.close()

    if updated:
        flash("Visitor approved successfully!")
    else:
        flash("Visitor not found.")

    return redirect("/dashboard")


@app.route("/reject/<int:visitor_id>", methods=["POST"])
def reject(visitor_id):
    conn = get_db()

    cursor = conn.execute("""
        UPDATE visitors
        SET status='Rejected'
        WHERE id=?
    """, (visitor_id,))

    conn.commit()
    updated = cursor.rowcount
    conn.close()

    if updated:
        flash("Visitor rejected successfully!")
    else:
        flash("Visitor not found.")

    return redirect("/dashboard")


@app.route("/exit/<int:visitor_id>")
def mark_exit(visitor_id):
    conn = get_db()

    cursor = conn.execute("""
        UPDATE visitors
        SET exit_time=?
        WHERE id=?
        AND status='Approved'
        AND entry_time IS NOT NULL
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        visitor_id
    ))

    conn.commit()
    updated = cursor.rowcount
    conn.close()

    if updated:
        flash("Visitor exit recorded successfully!")
    else:
        flash("Exit not recorded. Visitor must be approved and entered.")

    return redirect("/dashboard")


@app.route("/owner-login", methods=["GET", "POST"])
def owner_login():
    message = ""

    if request.method == "POST":
        flat = request.form.get("flat_number", "").strip()
        mobile = request.form.get("mobile", "").strip()
        otp = request.form.get("otp", "").strip()

        conn = get_db()

        owner = conn.execute("""
            SELECT * FROM owners
            WHERE flat_number=? AND mobile=?
        """, (flat, mobile)).fetchone()

        conn.close()

        if owner and otp == OWNER_OTP:
            session["owner_flat"] = flat
            session["owner_name"] = owner["name"]
            return redirect("/owner-dashboard")

        message = "Invalid details or OTP. Demo OTP: 654321."

    return page("Owner Login", f"""
        <h2>Owner Login</h2>
        <p>{message}</p>

        <form method="POST">
            <label>Flat Number</label>
            <select name="flat_number" required>
                <option value="">Select Flat</option>
                <option>101</option>
                <option>102</option>
                <option>103</option>
                <option>104</option>
            </select>

            <label>Mobile Number</label>
            <input name="mobile" placeholder="Demo Mobile (DEMO-101)" required>

            <label>OTP</label>
            <input name="otp" placeholder="OTP (654321)" required>

            <button type="submit">Login</button>
        </form>
    """)


@app.route("/owner-dashboard")
def owner_dashboard():
    if "owner_flat" not in session:
        return redirect("/owner-login")

    flat = session["owner_flat"]

    conn = get_db()

    visitors = conn.execute("""
        SELECT * FROM visitors
        WHERE flat_number=?
        ORDER BY id DESC
    """, (flat,)).fetchall()

    conn.close()

    content = f"<h2>Owner Dashboard - Flat {flat}</h2>"

    for v in visitors:
        photo = ""

        if v["photo"]:
            photo = f'<img src="/static/uploads/{v["photo"]}">'

        content += f"""
        <div class="card">
            <b>Visitor:</b> {v['name']}<br>
            Mobile: {v['mobile']}<br>
            Status: <b>{v['status']}</b><br>
            Entry: {v['entry_time'] or 'Not entered'}<br>
            Exit: {v['exit_time'] or 'Not exited'}<br>
            {photo}<br>

            <form class="inline" method="POST" action="/owner-approve/{v['id']}">
                <button type="submit">Approve</button>
            </form>

            <form class="inline" method="POST" action="/owner-reject/{v['id']}">
                <button class="danger" type="submit">Reject</button>
            </form>

            <a class="btn" href="/visitor-qr/{v['id']}">QR Code</a>
        </div>
        """

    content += '<a class="btn danger" href="/owner-logout">Logout</a>'

    return page("Owner Dashboard", content)


@app.route("/owner-approve/<int:visitor_id>", methods=["POST"])
def owner_approve(visitor_id):
    if "owner_flat" not in session:
        return redirect("/owner-login")

    conn = get_db()

    cursor = conn.execute("""
        UPDATE visitors
        SET status='Approved'
        WHERE id=? AND flat_number=?
    """, (visitor_id, session["owner_flat"]))

    conn.commit()
    updated = cursor.rowcount
    conn.close()

    if updated:
        flash("Visitor approved successfully!")
    else:
        flash("Visitor not found for your flat.")

    return redirect("/owner-dashboard")


@app.route("/owner-reject/<int:visitor_id>", methods=["POST"])
def owner_reject(visitor_id):
    if "owner_flat" not in session:
        return redirect("/owner-login")

    conn = get_db()

    cursor = conn.execute("""
        UPDATE visitors
        SET status='Rejected'
        WHERE id=? AND flat_number=?
    """, (visitor_id, session["owner_flat"]))

    conn.commit()
    updated = cursor.rowcount
    conn.close()

    if updated:
        flash("Visitor rejected successfully!")
    else:
        flash("Visitor not found for your flat.")

    return redirect("/owner-dashboard")


@app.route("/owner-logout")
def owner_logout():
    session.pop("owner_flat", None)
    session.pop("owner_name", None)
    return redirect("/")


@app.route("/search", methods=["GET", "POST"])
def search():
    results = []

    if request.method == "POST":
        keyword = request.form.get("keyword", "").strip()

        conn = get_db()

        results = conn.execute("""
            SELECT * FROM visitors
            WHERE name LIKE ?
            OR mobile LIKE ?
            OR flat_number LIKE ?
            ORDER BY id DESC
        """, (
            "%" + keyword + "%",
            "%" + keyword + "%",
            "%" + keyword + "%"
        )).fetchall()

        conn.close()

    content = """
        <h2>Search Visitors</h2>

        <form method="POST">
            <label>Search by name, mobile or flat</label>
            <input name="keyword" placeholder="Enter search details">
            <button type="submit">Search</button>
        </form>
    """

    for v in results:
        content += f"""
        <div class="card">
            <b>Name:</b> {v['name']}<br>
            Mobile: {v['mobile']}<br>
            Flat: {v['flat_number']}<br>
            Status: {v['status']}<br>
        </div>
        """

    return page("Search", content)


@app.route("/visitor-qr/<int:visitor_id>")
def visitor_qr(visitor_id):
    conn = get_db()

    visitor = conn.execute("""
        SELECT id FROM visitors WHERE id=?
    """, (visitor_id,)).fetchone()

    conn.close()

    if not visitor:
        return "Visitor not found", 404

    qr = qrcode.make(str(visitor_id))
    filename = f"visitor_{visitor_id}.png"

    qr.save(
        os.path.join(app.config["QR_FOLDER"], filename)
    )

    return redirect(url_for(
        "static",
        filename="qr/" + filename
    ))


@app.route("/api/scan-visitor", methods=["POST"])
def scan_visitor():
    data = request.get_json(silent=True) or {}

    visitor_id = str(data.get("visitor_id", "")).strip()

    if not visitor_id.isdigit():
        return jsonify({
            "success": False,
            "message": "Invalid QR Code."
        }), 400

    conn = get_db()

    visitor = conn.execute("""
        SELECT * FROM visitors WHERE id=?
    """, (int(visitor_id),)).fetchone()

    if not visitor:
        conn.close()
        return jsonify({
            "success": False,
            "message": "Visitor not found."
        }), 404

    if visitor["status"] != "Approved":
        conn.close()
        return jsonify({
            "success": False,
            "message": "Visitor is not approved. Entry denied."
        }), 403

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if not visitor["entry_time"]:
        conn.execute("""
            UPDATE visitors
            SET entry_time=?
            WHERE id=?
        """, (now, int(visitor_id)))

        message = "Entry recorded successfully!"

    elif not visitor["exit_time"]:
        conn.execute("""
            UPDATE visitors
            SET exit_time=?
            WHERE id=?
        """, (now, int(visitor_id)))

        message = "Exit recorded successfully!"

    else:
        conn.close()
        return jsonify({
            "success": False,
            "message": "Visitor has already exited."
        }), 400

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": message,
        "visitor": visitor["name"],
        "flat": visitor["flat_number"],
        "time": now
    })


@app.route("/scan-qr")
def scan_qr():
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>QR Scanner</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <script src="https://unpkg.com/html5-qrcode"></script>

        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f3f3f7;
                color: #292938;
                text-align: center;
                padding: 25px;
            }

            .scanner-card {
                max-width: 550px;
                margin: 30px auto;
                padding: 25px;
                background: white;
                border-radius: 16px;
                box-shadow: 0 8px 25px rgba(30, 25, 50, 0.08);
            }

            h2 {
                color: #242432;
            }

            #reader {
                width: 350px;
                max-width: 100%;
                margin: 20px auto;
            }

            #result {
                background: #eee9ff;
                color: #5536a5;
                padding: 15px;
                border-radius: 9px;
                font-size: 15px;
            }

            a {
                display: inline-block;
                margin-top: 15px;
                background: #7956d8;
                color: white;
                text-decoration: none;
                padding: 11px 20px;
                border-radius: 8px;
            }
        </style>
    </head>

    <body>
        <div class="scanner-card">
            <h2>Visitor QR Scanner</h2>
            <p>Scan the visitor QR code to record entry or exit.</p>

            <div id="reader"></div>

            <h3 id="result">Waiting for QR Code...</h3>

            <a href="/">Back to Home</a>
        </div>

        <script>
            let scanned = false;

            function onScanSuccess(decodedText) {
                if (scanned) return;

                scanned = true;

                document.getElementById("result").innerText =
                    "Checking visitor...";

                fetch("/api/scan-visitor", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        visitor_id: decodedText
                    })
                })
                .then(response => response.json())
                .then(data => {
                    document.getElementById("result").innerText =
                        data.message +
                        (data.visitor ? " Visitor: " + data.visitor : "") +
                        (data.flat ? " | Flat: " + data.flat : "") +
                        (data.time ? " | Time: " + data.time : "");
                })
                .catch(error => {
                    document.getElementById("result").innerText =
                        "Error verifying QR Code.";
                })
                .finally(() => {
                    setTimeout(() => {
                        scanned = false;
                    }, 3000);
                });
            }

            const scanner = new Html5QrcodeScanner(
                "reader",
                {
                    fps: 10,
                    qrbox: 250
                }
            );

            scanner.render(onScanSuccess);
        </script>
    </body>
    </html>
    """)


if __name__ == "__main__":
    create_database()
    app.run(host="0.0.0.0", port=5000, debug=True)

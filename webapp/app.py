from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "dev-secret"
DB = "bank.db"


def get_db():
    return sqlite3.connect(DB)


def current_user():
    return session.get("user_id")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        db = get_db()
        user = db.execute(
            "SELECT id FROM users WHERE username=? AND password=?",
            (request.form["username"], request.form["password"]),
        ).fetchone()

        if user:
            session["user_id"] = user[0]
            return redirect(url_for("account"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/", methods=["GET", "POST"])
def account():
    if not current_user():
        return redirect(url_for("login"))

    db = get_db()

    # Current user
    user = db.execute(
        "SELECT id, username, balance FROM users WHERE id=?",
        (current_user(),),
    ).fetchone()

    # Other users for transfers
    users = db.execute(
        "SELECT id, username FROM users WHERE id != ?",
        (current_user(),),
    ).fetchall()

    # Handle transfer
    if request.method == "POST":
        receiver = request.form["receiver"]
        amount = float(request.form["amount"])

        db.execute(
            "UPDATE users SET balance = balance - ? WHERE id=?",
            (amount, current_user()),
        )
        db.execute(
            "UPDATE users SET balance = balance + ? WHERE id=?",
            (amount, receiver),
        )
        db.execute(
            """
            INSERT INTO transactions
            (sender_id, receiver_id, amount, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (current_user(), receiver, amount, datetime.utcnow().isoformat()),
        )
        db.commit()

        return redirect(url_for("account"))

    # Transactions for table display
    transactions = db.execute(
        """
        SELECT t.created_at, u1.username, u2.username, t.amount
        FROM transactions t
        JOIN users u1 ON t.sender_id = u1.id
        JOIN users u2 ON t.receiver_id = u2.id
        WHERE t.sender_id = ? OR t.receiver_id = ?
        ORDER BY t.created_at DESC
        """,
        (current_user(), current_user()),
    ).fetchall()

    # =========================
    # Balance-over-time chart
    # =========================

    raw_tx = db.execute(
        """
        SELECT sender_id, receiver_id, amount, created_at
        FROM transactions
        WHERE sender_id = ? OR receiver_id = ?
        ORDER BY created_at ASC
        """,
        (current_user(), current_user()),
    ).fetchall()

    chart_labels = []
    chart_values = []

    balance = user[2]  # current balance

    # Walk backwards to reconstruct history
    history = []

    for sender_id, receiver_id, amount, created_at in reversed(raw_tx):
        history.append((created_at, balance))

        if sender_id == current_user():
            balance += amount
        else:
            balance -= amount

    # Reverse again for chart direction
    history.reverse()

    for ts, bal in history:
        chart_labels.append(ts[:10])  # YYYY-MM-DD
        chart_values.append(round(bal, 2))

    return render_template(
        "account.html",
        user=user,
        users=users,
        transactions=transactions,
        chart_labels=chart_labels,
        chart_values=chart_values,
    )

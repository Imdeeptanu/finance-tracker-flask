# Finance Tracker - CS50x 2026 Final Project
# Author: Imdeeptanu
# AI Assistance: CS50 Duck (cs50.ai) was used to help generate and debug code.
# All logic, structure, and design decisions were guided by the author.

from flask import Flask, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
import sqlite3

app = Flask(__name__)

app.jinja_env.filters['inr'] = lambda x: "{:,.2f}".format(x)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

def get_db():
    conn = sqlite3.connect("finance.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    if not session.get("user_id"):
        return redirect("/login")
    db = get_db()
    user_id = session["user_id"]
    income = db.execute("SELECT SUM(amount) as total FROM transactions WHERE user_id = ? AND type = 'income'", (user_id,)).fetchone()["total"] or 0
    expenses = db.execute("SELECT SUM(amount) as total FROM transactions WHERE user_id = ? AND type = 'expense'", (user_id,)).fetchone()["total"] or 0
    balance = income - expenses
    transactions = db.execute("SELECT * FROM transactions WHERE user_id = ? ORDER BY date DESC LIMIT 5", (user_id,)).fetchall()
    chart_data = db.execute("""
        SELECT c.name, SUM(t.amount) as total
        FROM transactions t
        JOIN categories c ON t.category_id = c.id
        WHERE t.user_id = ? AND t.type = 'expense'
        GROUP BY c.name
    """, (user_id,)).fetchall()
    labels = [row["name"] for row in chart_data]
    values = [row["total"] for row in chart_data]
    return render_template("index.html", income=income, expenses=expenses, balance=balance, transactions=transactions, labels=labels, values=values)

@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear()
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if not user or not check_password_hash(user["hash"], password):
            return "Invalid username or password"
        session["user_id"] = user["id"]
        return redirect("/")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")
        if not username or not password or not confirmation:
            return "All fields are required"
        if password != confirmation:
            return "Passwords do not match"
        hash = generate_password_hash(password)
        try:
            db = get_db()
            db.execute("INSERT INTO users (username, hash) VALUES (?, ?)", (username, hash))
            db.commit()
            return redirect("/login")
        except:
            return "Username already taken"
    return render_template("register.html")

@app.route("/add", methods=["GET", "POST"])
def add():
    if not session.get("user_id"):
        return redirect("/login")
    db = get_db()
    if request.method == "POST":
        type = request.form.get("type")
        amount = request.form.get("amount")
        category_id = request.form.get("category_id")
        description = request.form.get("description")
        date = request.form.get("date")
        if not type or not amount or not category_id or not date:
            return "All fields are required"
        db.execute("INSERT INTO transactions (user_id, type, amount, category_id, description, date) VALUES (?, ?, ?, ?, ?, ?)",
            (session["user_id"], type, amount, category_id, description, date))
        db.commit()
        return redirect("/")
    categories = db.execute("SELECT * FROM categories").fetchall()
    return render_template("add.html", categories=categories)

@app.route("/history")
def history():
    if not session.get("user_id"):
        return redirect("/login")
    db = get_db()
    type = request.args.get("type", "")
    category_id = request.args.get("category_id", "")
    query = """
        SELECT t.*, c.name as category_name
        FROM transactions t
        JOIN categories c ON t.category_id = c.id
        WHERE t.user_id = ?
    """
    params = [session["user_id"]]
    if type:
        query += " AND t.type = ?"
        params.append(type)
    if category_id:
        query += " AND t.category_id = ?"
        params.append(category_id)
    query += " ORDER BY t.date DESC"
    transactions = db.execute(query, params).fetchall()
    categories = db.execute("SELECT * FROM categories").fetchall()
    return render_template("history.html", transactions=transactions, categories=categories, type=type, category_id=category_id)

@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    if not session.get("user_id"):
        return redirect("/login")
    db = get_db()
    db.execute("DELETE FROM transactions WHERE id = ? AND user_id = ?", (id, session["user_id"]))
    db.commit()
    return redirect("/history")

@app.route("/budget", methods=["GET", "POST"])
def budget():
    if not session.get("user_id"):
        return redirect("/login")
    db = get_db()
    if request.method == "POST":
        category_id = request.form.get("category_id")
        amount = request.form.get("amount")
        month = request.form.get("month")
        existing = db.execute("SELECT * FROM budgets WHERE user_id = ? AND category_id = ? AND month = ?",
            (session["user_id"], category_id, month)).fetchone()
        if existing:
            db.execute("UPDATE budgets SET amount = ? WHERE user_id = ? AND category_id = ? AND month = ?",
                (amount, session["user_id"], category_id, month))
        else:
            db.execute("INSERT INTO budgets (user_id, category_id, amount, month) VALUES (?, ?, ?, ?)",
                (session["user_id"], category_id, amount, month))
        db.commit()
        return redirect("/budget")
    categories = db.execute("SELECT * FROM categories").fetchall()
    budgets_raw = db.execute("""
        SELECT b.*, c.name as category_name,
        COALESCE((SELECT SUM(amount) FROM transactions
            WHERE user_id = b.user_id AND category_id = b.category_id
            AND strftime('%Y-%m', date) = b.month
            AND type = 'expense'), 0) as spent
        FROM budgets b
        JOIN categories c ON b.category_id = c.id
        WHERE b.user_id = ?
        ORDER BY b.month DESC
    """, (session["user_id"],)).fetchall()
    budgets = []
    for b in budgets_raw:
        b = dict(b)
        b["percent"] = (b["spent"] / b["amount"]) * 100 if b["amount"] > 0 else 0
        budgets.append(b)
    return render_template("budget.html", categories=categories, budgets=budgets)

import os
import re
import sqlite3

from datetime import datetime

from flask import Flask, render_template, request, jsonify


app = Flask(__name__)

DATABASE = "expenses.db"


# ---------------- DATABASE ----------------

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    
    conn = get_db_connection()

    # Create table if it does not exist
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            created_at TEXT
        )
    """)

    # Check existing database columns
    cursor = conn.execute("PRAGMA table_info(expenses)")

    columns = [row["name"] for row in cursor.fetchall()]

    # Add created_at if missing
    if "created_at" not in columns:

        conn.execute("""
            ALTER TABLE expenses
            ADD COLUMN created_at TEXT
        """)

        # Update existing records
        conn.execute("""
            UPDATE expenses
            SET created_at = CURRENT_TIMESTAMP
            WHERE created_at IS NULL
        """)

    conn.commit()
    conn.close()


# ---------------- EXPENSE CATEGORY ----------------

def detect_category(description):

    text = description.lower()

    categories = {
        "Food": [
            "food", "lunch", "dinner", "breakfast",
            "restaurant", "pizza", "burger", "coffee",
            "snacks", "groceries", "hotel"
        ],

        "Transport": [
            "bus", "train", "auto", "taxi", "uber",
            "ola", "petrol", "diesel", "fuel",
            "transport", "travel", "ride"
        ],

        "Shopping": [
            "shopping", "clothes", "shoes", "dress",
            "amazon", "flipkart", "purchase"
        ],

        "Entertainment": [
            "movie", "cinema", "game", "netflix",
            "spotify", "entertainment"
        ],

        "Bills": [
            "electricity", "water bill", "internet",
            "mobile recharge", "recharge", "bill"
        ],

        "Health": [
            "medicine", "doctor", "hospital",
            "medical", "pharmacy"
        ],

        "Education": [
            "books", "college", "course", "tuition",
            "education", "fees"
        ]
    }

    for category, keywords in categories.items():

        for keyword in keywords:

            if keyword in text:
                return category

    return "Other"


# ---------------- EXPENSE EXTRACTION ----------------

def extract_expense(message):

    # Find amounts such as 500, 500rs, Rs.500, ₹500, 1,500
    amount_match = re.search(
        r'(?:₹|rs\.?\s*)?\s*(\d+(?:,\d{3})*(?:\.\d{1,2})?)\s*(?:rs\.?|rupees?)?',
        message,
        re.IGNORECASE
    )

    if not amount_match:
        return None

    try:
        amount = float(amount_match.group(1).replace(",", ""))
    except ValueError:
        return None

    if amount <= 0:
        return None

    category = detect_category(message)

    return {
        "description": message.strip(),
        "amount": amount,
        "category": category
    }


# ---------------- HOME PAGE ----------------

@app.route("/")
def home():
    return render_template("index.html")


# ---------------- ADD EXPENSE ----------------

@app.route("/api/expenses", methods=["POST"])
def add_expense():

    data = request.get_json(silent=True) or {}

    message = data.get("message", "").strip()

    if not message:
        return jsonify({
            "success": False,
            "message": "Please enter an expense."
        }), 400

    expense = extract_expense(message)

    if expense is None:
        return jsonify({
            "success": False,
            "message": "I couldn't identify the amount. Example: I spent 250 on lunch."
        }), 400

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO expenses
        (description, amount, category, created_at)
        VALUES (?, ?, ?, ?)
    """, (
        expense["description"],
        expense["amount"],
        expense["category"],
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Expense recorded successfully!",
        "expense": expense
    })


# ---------------- GET EXPENSE HISTORY ----------------

@app.route("/api/expenses", methods=["GET"])
def get_expenses():

    conn = get_db_connection()

    rows = conn.execute("""
        SELECT * FROM expenses
        ORDER BY id DESC
    """).fetchall()

    total = conn.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
    """).fetchone()[0]

    count = conn.execute("""
        SELECT COUNT(*)
        FROM expenses
    """).fetchone()[0]

    categories = conn.execute("""
        SELECT category, SUM(amount) AS total
        FROM expenses
        GROUP BY category
        ORDER BY total DESC
    """).fetchall()

    expenses = [dict(row) for row in rows]

    category_data = [
        {
            "category": row["category"],
            "total": row["total"]
        }
        for row in categories
    ]

    conn.close()

    return jsonify({
        "success": True,
        "total": total,
        "count": count,
        "category_count": len(category_data),
        "categories": category_data,
        "expenses": expenses[:10]
    })


# ---------------- DELETE EXPENSE ----------------

@app.route("/api/expenses/<int:expense_id>", methods=["DELETE"])
def delete_expense(expense_id):

    conn = get_db_connection()

    cursor = conn.execute(
        "DELETE FROM expenses WHERE id = ?",
        (expense_id,)
    )

    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return jsonify({
            "success": False,
            "message": "Expense not found."
        }), 404

    return jsonify({
        "success": True,
        "message": "Expense deleted successfully."
    })


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":

    initialize_database()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
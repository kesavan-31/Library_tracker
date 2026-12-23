
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "library_tracker_secret"

DATABASE = "library.db"


# Database connection
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            category TEXT NOT NULL,
            status TEXT DEFAULT 'Available'
        )
    """)

    conn.commit()
    conn.close()


# Home page - List and search books
@app.route("/")
def index():
    search = request.args.get("search", "")

    conn = get_db_connection()

    if search:
        books = conn.execute(
            "SELECT * FROM books WHERE title LIKE ? ORDER BY id DESC",
            ('%' + search + '%',)
        ).fetchall()
    else:
        books = conn.execute(
            "SELECT * FROM books ORDER BY id DESC"
        ).fetchall()

    total = conn.execute(
        "SELECT COUNT(*) FROM books"
    ).fetchone()[0]

    available = conn.execute(
        "SELECT COUNT(*) FROM books WHERE status='Available'"
    ).fetchone()[0]

    issued = conn.execute(
        "SELECT COUNT(*) FROM books WHERE status='Issued'"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        books=books,
        total=total,
        available=available,
        issued=issued,
        search=search
    )


# Add new book
@app.route("/add", methods=["POST"])
def add_book():
    title = request.form.get("title", "").strip()
    author = request.form.get("author", "").strip()
    category = request.form.get("category", "").strip()

    if not title or not author or not category:
        flash("Please fill all fields!", "error")
        return redirect(url_for("index"))

    conn = get_db_connection()

    conn.execute(
        "INSERT INTO books (title, author, category) VALUES (?, ?, ?)",
        (title, author, category)
    )

    conn.commit()
    conn.close()

    flash("Book added successfully!", "success")
    return redirect(url_for("index"))


# Issue book
@app.route("/issue/<int:book_id>")
def issue_book(book_id):
    conn = get_db_connection()

    cursor = conn.execute(
        "UPDATE books SET status='Issued' WHERE id=? AND status='Available'",
        (book_id,)
    )

    conn.commit()
    conn.close()

    if cursor.rowcount > 0:
        flash("Book issued successfully!", "success")
    else:
        flash("Book is already issued or not found!", "error")

    return redirect(url_for("index"))


# Return book
@app.route("/return/<int:book_id>")
def return_book(book_id):
    conn = get_db_connection()

    cursor = conn.execute(
        "UPDATE books SET status='Available' WHERE id=? AND status='Issued'",
        (book_id,)
    )

    conn.commit()
    conn.close()

    if cursor.rowcount > 0:
        flash("Book returned successfully!", "success")
    else:
        flash("Book is already available or not found!", "error")

    return redirect(url_for("index"))


if __name__ == "__main__":
    create_table()
    app.run(host="0.0.0.0", port=5000, debug=False)

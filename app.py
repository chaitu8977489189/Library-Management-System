
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.config["SECRET_KEY"] = "library-management-secret-key-2026"
DATABASE = "library.db"


# Connect to database
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create books table
def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            category TEXT NOT NULL,
            status TEXT DEFAULT 'Available'
        )
    """)

    # Create students table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            department TEXT NOT NULL
        )
    """)

    conn.commit()

    # Insert sample books only when database is empty
    count = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]

    if count == 0:
        sample_books = [
            ("Python Programming", "Mark Lutz", "Programming", "Available"),
            ("Digital Electronics", "Morris Mano", "Electronics", "Issued"),
            ("Data Structures", "Seymour Lipschutz", "Computer Science", "Available"),
            ("Database Systems", "Raghu Ramakrishnan", "Database", "Available")
        ]

        conn.executemany("""
            INSERT INTO books (title, author, category, status)
            VALUES (?, ?, ?, ?)
        """, sample_books)

        conn.commit()

    # Create issue records table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS issue_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            issue_date TEXT NOT NULL,
            return_date TEXT,
            status TEXT DEFAULT 'Issued'
        )
    """)
    # Add new columns if they do not already exist
    columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(issue_records)").fetchall()
    ]

    if "due_date" not in columns:
        conn.execute(
            "ALTER TABLE issue_records ADD COLUMN due_date TEXT"
        )

    if "fine_amount" not in columns:
        conn.execute(
            "ALTER TABLE issue_records ADD COLUMN fine_amount REAL DEFAULT 0"
        )
    # Admin Login Table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
        # Add profile columns to admins table
    admin_columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(admins)").fetchall()
    ]

    if "full_name" not in admin_columns:
        conn.execute(
            "ALTER TABLE admins ADD COLUMN full_name TEXT"
        )

    if "email" not in admin_columns:
        conn.execute(
            "ALTER TABLE admins ADD COLUMN email TEXT"
        )

    admin = conn.execute(
        "SELECT * FROM admins WHERE username = ?",
        ("admin",)
    ).fetchone()

    if admin is None:
        password_hash = generate_password_hash("Admin@12345")

        conn.execute(
            "INSERT INTO admins (username, password) VALUES (?, ?)",
            ("admin", password_hash)
        )

    conn.commit()
    conn.close()
# Admin Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()

        admin = conn.execute(
            "SELECT * FROM admins WHERE username = ?",
            (username,)
        ).fetchone()

        conn.close()

        if admin and check_password_hash(admin["password"], password):
            session["admin"] = admin["username"]
            return redirect(url_for("dashboard"))

        flash("Invalid username or password!")

    return render_template("login.html")
# Login Required Decorator
def login_required(route_function):
    @wraps(route_function)
    def wrapper(*args, **kwargs):
        if "admin" not in session:
            return redirect(url_for("login"))

        return route_function(*args, **kwargs)

    return wrapper
# Admin Logout
@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect(url_for("login"))
# Settings Page
@app.route("/settings")
@login_required
def settings():

    backup_folder = "backups"
    os.makedirs(backup_folder, exist_ok=True)

    backup_files = sorted(
        [f for f in os.listdir(backup_folder) if f.endswith(".db")],
        reverse=True
    )

    return render_template("settings.html", backup_files=backup_files)
# Database Backup
@app.route("/backup-database")
@login_required
def backup_database():


    backup_folder = "backups"
    os.makedirs(backup_folder, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    backup_path = os.path.join(
        backup_folder,
        f"library_backup_{timestamp}.db"
    )

    source = get_db()
    destination = sqlite3.connect(backup_path)

    source.backup(destination)

    destination.close()
    source.close()

    flash("Database backup created successfully!", "success")

    return redirect(url_for("settings"))


# Database Restore
@app.route("/restore-database", methods=["POST"])
@login_required
def restore_database():

    backup_file = request.form.get("backup_file")
    backup_folder = "backups"

    if not backup_file or os.path.basename(backup_file) != backup_file:
        flash("Invalid backup file!")
        return redirect(url_for("settings"))

    backup_path = os.path.join(backup_folder, backup_file)

    if not os.path.isfile(backup_path):
        flash("Backup file not found!")
        return redirect(url_for("settings"))

    try:
        source = sqlite3.connect(backup_path)
        destination = get_db()

        source.backup(destination)

        source.close()
        destination.close()

        flash("Database restored successfully!", "success")

    except sqlite3.Error:
        flash("Database restore failed!")

    return redirect(url_for("settings"))


    backup_folder = "backups"
    os.makedirs(backup_folder, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    backup_path = os.path.join(
        backup_folder,
        f"library_backup_{timestamp}.db"
    )

    source = get_db()
    destination = sqlite3.connect(backup_path)

    source.backup(destination)

    destination.close()
    source.close()

    flash("Database backup created successfully!", "success")

    return redirect(url_for("settings"))


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    conn = get_db()

    admin = conn.execute(
        "SELECT * FROM admins WHERE username = ?",
        (session["admin"],)
    ).fetchone()

    if request.method == "POST":

        full_name = request.form["full_name"].strip()
        username = request.form["username"].strip()
        email = request.form["email"].strip()

        if not full_name or not username or not email:
            conn.close()
            flash("All fields are required!")
            return redirect(url_for("profile"))

        existing_admin = conn.execute(
            "SELECT id FROM admins WHERE username = ? AND id != ?",
            (username, admin["id"])
        ).fetchone()

        if existing_admin:
            conn.close()
            flash("Username already exists!")
            return redirect(url_for("profile"))

        conn.execute(
            """
            UPDATE admins
            SET full_name = ?, username = ?, email = ?
            WHERE id = ?
            """,
            (full_name, username, email, admin["id"])
        )

        conn.commit()

        session["admin"] = username

        conn.close()

        flash("Profile updated successfully!", "success")
        return redirect(url_for("profile"))

    conn.close()

    return render_template("profile.html", admin=admin)


# Reports and Analytics
@app.route("/reports")
@login_required
def reports():

    conn = get_db()

    total_books = conn.execute(
        "SELECT COUNT(*) FROM books"
    ).fetchone()[0]

    available_books = conn.execute(
        "SELECT COUNT(*) FROM books WHERE status = 'Available'"
    ).fetchone()[0]

    issued_books = conn.execute(
        "SELECT COUNT(*) FROM books WHERE status = 'Issued'"
    ).fetchone()[0]

    total_students = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    returned_books = conn.execute(
        "SELECT COUNT(*) FROM issue_records WHERE status = 'Returned'"
    ).fetchone()[0]

    total_fines = conn.execute(
        "SELECT COALESCE(SUM(fine_amount), 0) FROM issue_records"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "reports.html",
        total_books=total_books,
        available_books=available_books,
        issued_books=issued_books,
        total_students=total_students,
        returned_books=returned_books,
        total_fines=total_fines
    )


# Change Admin Password
@app.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():

    if request.method == "POST":

        current_password = request.form["current_password"]
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]

        conn = get_db()

        admin = conn.execute(
            "SELECT * FROM admins WHERE username = ?",
            (session["admin"],)
        ).fetchone()

        if not check_password_hash(admin["password"], current_password):
            conn.close()
            flash("Current password is incorrect!")
            return redirect(url_for("change_password"))

        if new_password != confirm_password:
            conn.close()
            flash("New passwords do not match!")
            return redirect(url_for("change_password"))

        if len(new_password) < 8:
            conn.close()
            flash("Password must contain at least 8 characters!")
            return redirect(url_for("change_password"))

        new_password_hash = generate_password_hash(new_password)

        conn.execute(
            "UPDATE admins SET password = ? WHERE username = ?",
            (new_password_hash, session["admin"])
        )

        conn.commit()
        conn.close()

        flash("Password updated successfully!")
        return redirect(url_for("settings"))

    return render_template("change_password.html")

# Dashboard
@app.route("/")
@login_required
def dashboard():
    conn = get_db()

    books = conn.execute(
        "SELECT * FROM books ORDER BY id DESC"
    ).fetchall()

    total_books = len(books)
    issued_books = sum(1 for book in books if book["status"] == "Issued")
    available_books = total_books - issued_books
    total_students = conn.execute(
    "SELECT COUNT(*) FROM students"
).fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        books=books,
        total_books=total_books,
        issued_books=issued_books,
        available_books=available_books,
        total_students=total_students
    )


# Add new book
@app.route("/add", methods=["GET", "POST"])
@login_required
def add_book():
    if request.method == "POST":

        title = request.form["title"].strip()
        author = request.form["author"].strip()
        category = request.form["category"].strip()

        if not title or not author or not category:
            return "All fields are required!", 400

        conn = get_db()

        conn.execute("""
            INSERT INTO books (title, author, category)
            VALUES (?, ?, ?)
        """, (title, author, category))

        conn.commit()
        conn.close()

        return redirect(url_for("dashboard"))

    return render_template("book_form.html", book=None)


# Edit existing book
@app.route("/edit/<int:book_id>", methods=["GET", "POST"])
@login_required
def edit_book(book_id):
    conn = get_db()

    book = conn.execute(
        "SELECT * FROM books WHERE id = ?", (book_id,)
    ).fetchone()

    if book is None:
        conn.close()
        return "Book not found!", 404

    if request.method == "POST":

        title = request.form["title"].strip()
        author = request.form["author"].strip()
        category = request.form["category"].strip()
        status = request.form["status"]

        if not title or not author or not category:
            conn.close()
            return "All fields are required!", 400

        conn.execute("""
            UPDATE books
            SET title = ?, author = ?, category = ?, status = ?
            WHERE id = ?
        """, (title, author, category, status, book_id))

        conn.commit()
        conn.close()

        return redirect(url_for("dashboard"))

    conn.close()
    return render_template("book_form.html", book=book)

# Book Details Page
@app.route("/book/<int:book_id>")
@login_required
def book_details(book_id):
    conn = get_db()

    book = conn.execute(
        "SELECT * FROM books WHERE id = ?",
        (book_id,)
    ).fetchone()

    conn.close()

    if book is None:
        return "Book not found!", 404

    return render_template("book_details.html", book=book)
# Delete book
@app.route("/delete/<int:book_id>", methods=["POST"])
@login_required
def delete_book(book_id):
    conn = get_db()

    conn.execute(
        "DELETE FROM books WHERE id = ?", (book_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))

# Students Page
@app.route("/students")
@login_required
def students():
    conn = get_db()
    students_list = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()
    conn.close()

    return render_template(
        "students.html",
        students=students_list
    )


# Add Student
@app.route("/students/add", methods=["POST"])
@login_required
def add_student():
    name = request.form["name"].strip()
    email = request.form["email"].strip()
    phone = request.form["phone"].strip()
    department = request.form["department"].strip()

    if not name or not email or not phone or not department:
        return "All fields are required!", 400

    conn = get_db()
    conn.execute("""
        INSERT INTO students (name, email, phone, department)
        VALUES (?, ?, ?, ?)
    """, (name, email, phone, department))

    conn.commit()
    conn.close()

    return redirect(url_for("students"))

# Edit Student
@app.route("/students/edit/<int:student_id>", methods=["GET", "POST"])
@login_required
def edit_student(student_id):
    conn = get_db()

    student = conn.execute(
        "SELECT * FROM students WHERE id = ?", (student_id,)
    ).fetchone()

    if student is None:
        conn.close()
        return "Student not found!", 404

    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        phone = request.form["phone"].strip()
        department = request.form["department"].strip()

        if not name or not email or not phone or not department:
            conn.close()
            return "All fields are required!", 400

        conn.execute("""
            UPDATE students
            SET name = ?, email = ?, phone = ?, department = ?
            WHERE id = ?
        """, (name, email, phone, department, student_id))

        conn.commit()
        conn.close()

        return redirect(url_for("students"))

    conn.close()
    return render_template("student_form.html", student=student)


# Delete Student
@app.route("/students/delete/<int:student_id>", methods=["POST"])
@login_required
def delete_student(student_id):
    conn = get_db()

    conn.execute(
        "DELETE FROM students WHERE id = ?", (student_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("students"))


# Issue Books Page
@app.route("/issue-books")
@login_required
def issue_books():
    conn = get_db()

    available_books = conn.execute(
        "SELECT * FROM books WHERE status = 'Available'"
    ).fetchall()

    students_list = conn.execute(
        "SELECT * FROM students ORDER BY name"
    ).fetchall()

    issue_records = conn.execute("""
        SELECT issue_records.*, books.title, students.name
        FROM issue_records
        JOIN books ON issue_records.book_id = books.id
        JOIN students ON issue_records.student_id = students.id
        ORDER BY issue_records.id DESC
    """).fetchall()

    conn.close()

    return render_template(
        "issue_books.html",
        books=available_books,
        students=students_list,
        records=issue_records
    )


# Issue a Book
@app.route("/issue-books/add", methods=["POST"])
@login_required
def add_issue():
    book_id = request.form["book_id"]
    student_id = request.form["student_id"]

    conn = get_db()

    book = conn.execute(
        "SELECT * FROM books WHERE id = ? AND status = 'Available'",
        (book_id,)
    ).fetchone()

    student = conn.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()

    if book is None or student is None:
        conn.close()
        return "Invalid book or student. Please try again.", 400

    conn.execute("""
    INSERT INTO issue_records
    (book_id, student_id, issue_date, due_date, fine_amount)
    VALUES (?, ?, DATE('now'), DATE('now', '+14 days'), 0)
""", (book_id, student_id))

    conn.execute(
        "UPDATE books SET status = 'Issued' WHERE id = ?",
        (book_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("issue_books"))

# Return Books Page
@app.route("/return-books")
@login_required
def return_books():
    conn = get_db()

    records = conn.execute("""
    SELECT
        issue_records.id,
        issue_records.issue_date,
        issue_records.due_date,
        issue_records.return_date,
        issue_records.status,
        issue_records.fine_amount,
        books.id AS book_id,
        books.title,
        students.name
    FROM issue_records
    JOIN books ON issue_records.book_id = books.id
    JOIN students ON issue_records.student_id = students.id
    ORDER BY issue_records.id DESC
""").fetchall()

    conn.close()

    return render_template(
        "return_books.html",
        records=records
    )


# Return a Book
@app.route("/return-books/<int:record_id>", methods=["POST"])
@login_required
def process_return(record_id):
    conn = get_db()

    record = conn.execute("""
        SELECT * FROM issue_records
        WHERE id = ? AND status = 'Issued'
    """, (record_id,)).fetchone()

    if record is None:
        conn.close()
        return "Issue record not found or book already returned!", 404

    conn.execute("""
    UPDATE issue_records
    SET status = 'Returned',
        return_date = DATE('now'),
        fine_amount = CASE
            WHEN due_date IS NOT NULL THEN
                MAX(0, CAST(
                    julianday(DATE('now')) - julianday(due_date)
                    AS INTEGER
                )) * 5
            ELSE 0
        END
    WHERE id = ?
""", (record_id,))

    conn.execute("""
        UPDATE books
        SET status = 'Available'
        WHERE id = ?
    """, (record["book_id"],))

    conn.commit()
    conn.close()

    return redirect(url_for("return_books"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)

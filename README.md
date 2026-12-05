# 📚 BookNest – Library Management System

A web-based Library Management System built using **Python Flask, SQLite, HTML, CSS, and JavaScript**. BookNest helps administrators efficiently manage books, students, book issuing, returns, and library records through a simple web interface.
## 📸 Application Preview

### Dashboard

![BookNest Dashboard](screenshots/dashboard.webp)
## 🚀 Features

- **Admin Authentication:** Secure login, logout, and password management.
- **Dashboard:** View total books, available books, issued books, and registered students.
- **Book Management:** Add, edit, delete, and view book details.
- **Student Management:** Register, update, delete, and search student records.
- **Issue Books:** Issue available books to registered students.
- **Return Books:** Manage book returns and track return status.
- **Due Date Management:** Automatically calculate book due dates.
- **Fine Calculation:** Calculate late return fines at ₹5 per day.
- **Search & Filters:** Search and filter books and student records.
- **Admin Profile:** Update administrator profile information.
- **Reports & Analytics:** View library statistics and fine information.
- **Database Backup & Restore:** Create database backups and restore previous records.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| SQLite | Database management |
| HTML5 | Page structure |
| CSS3 | Styling and responsive design |
| JavaScript | Search and interactive functionality |
| Git & GitHub | Version control |

## 📂 Project Structure

```text
Library-Management-System/
│
├── app.py
├── library.db
├── templates/
│   ├── dashboard.html
│   ├── login.html
│   ├── book_form.html
│   ├── book_details.html
│   ├── students.html
│   ├── student_form.html
│   ├── issue_books.html
│   ├── return_books.html
│   ├── settings.html
│   ├── change_password.html
│   ├── profile.html
│   └── reports.html
│
├── static/
│   └── style.css
│
├── backups/
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/chaitu8977489189/Library-Management-System.git
```

### 2. Navigate to the project directory

```bash
cd Library-Management-System
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install Flask
```

### 6. Run the application

```bash
python app.py
```

### 7. Open in browser

```text
http://127.0.0.1:5000
```

The SQLite database is initialized automatically when the application starts.

## 🔐 Default Admin Login

For a fresh database, the application creates an initial administrator account:

- Username: `admin`
- Initial Password: `Admin@12345`

Change the initial password immediately after your first login.

## 🔮 Future Improvements

- Deploy the application to a cloud hosting platform.
- Add advanced reporting and data visualization.
- Improve role-based access control.
- Add automated database backup scheduling.

## 👨‍💻 Author

**Sai Chaitanya**

B.Tech – Electronics and Communication Engineering  
IIT (BHU), Varanasi

---

⭐ If you find this project useful, consider giving the repository a star!
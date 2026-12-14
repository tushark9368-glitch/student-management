# CampusERP — Student Management System

Desktop Student / Faculty management app built with **Python + Tkinter + SQLite**.

Faculty can manage courses, students, results, and attendance.  
Students can view their own profile, results, and attendance.

---

## Features

| Module | Description |
|--------|-------------|
| **Login / Register** | Faculty & student login, forgot password, faculty registration |
| **Dashboard (Faculty)** | Courses, students, results, attendance, reports |
| **Student Dashboard** | Profile, results, attendance (own records only) |
| **Courses** | Add / manage courses & subjects |
| **Students** | Student records (roll, course, section, contact, etc.) |
| **Results** | Exam marks by subject |
| **Attendance** | Mark & view attendance |
| **Reports** | Summary reports |
| **Theme** | Light / dark mode toggle |

---

## Project structure

```
student-management/
├── main.py                 # Entry point → Login window
├── login.py
├── register.py
├── Dashboard.py            # Faculty dashboard
├── student_dashboard.py    # Student dashboard
├── student.py
├── course.py
├── result.py
├── attendance.py
├── view_attendance.py
├── report.py
├── db_config.py            # SQLite connection & schema
├── Database.py / create_db.py
├── session.py              # Logged-in user session
├── ui_theme.py             # Theme, colors, fonts
├── rms.db                  # SQLite database (sample data)
├── images/                 # UI assets
├── requirements.txt
└── README.md
```

---

## Requirements

- **Python 3.10+** (3.12 / 3.13 / 3.14 also fine)
- **Tkinter** (usually bundled with Python)

| OS | Notes |
|----|--------|
| Windows | Install from [python.org](https://www.python.org/downloads/) — tick **Add to PATH** and **tcl/tk** |
| macOS | `brew install python-tk` if Tkinter is missing |
| Linux | `sudo apt install python3-tk` (Debian/Ubuntu) |

No pip packages are required for the app.

---

## How to run

```bash
# Clone
git clone https://github.com/<your-username>/student-management.git
cd student-management

# Run
python main.py
```

Or open the folder in **VS Code** and run `main.py`.

---

## Sample login (included database)

| Role | Login | Password |
|------|--------|----------|
| **Faculty** | `t@gmail.com` | `ii` |
| **Student** | Roll No: `1` | `1111` |

You can register more faculty accounts from the Register screen, or add students from the Faculty dashboard.

> Students without a stored password fall back to `student123` (see `login.py`).

---

## Database

- File: `rms.db` (SQLite)
- Tables are auto-created / migrated on startup via `db_config.ensure_tables()`
- To reset schema only: `python create_db.py`

---

## Screenshots / modules

- **Faculty**: Courses · Students · Results · Attendance · Reports  
- **Student**: Home · Profile · My Results · My Attendance  

---

## License

This project is provided for educational / portfolio use.  
Add a license of your choice (MIT, Apache-2.0, etc.) if you publish it.

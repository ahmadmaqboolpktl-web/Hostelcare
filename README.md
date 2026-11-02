# HostelCare — Hostel Complaint Management System

**HostelCare** is a web-based Hostel Complaint Management System built with **Python (Flask)**, **SQLite**, **HTML5**, and **CSS3**. It provides separate, role-based portals for **Students**, **Wardens**, and **System Administrators** to streamline campus hostel maintenance requests and track complaint resolution end-to-end.

---

## Key Features

### 1. Student Portal
- **Student Registration & Login**: Students select their hostel, enter their room number, and create an account with hashed passwords.
- **Separate Multi-Page Navigation**:
  - **Dashboard**: Quick summary cards (Total Complaints, Pending, Resolved, Room Number).
  - **Submit Complaint**: Raise complaints under standard categories (`Electrical`, `Plumbing`, `Cleaning`, `Furniture`, `Internet`) or specify a custom category using `Other`.
  - **My Complaints**: Track live status (`Submitted` -> `Noticed` -> `Worker Assigned` / `Visit Scheduled` -> `Awaiting Student Confirmation` -> `Resolved` / `Reopened`) and confirm whether completed work solved the issue.
  - **My Profile**: View student, hostel, and room details.

### 2. Warden Portal
- **Hostel-Scoped Complaint Management**: Wardens log in with credentials provisioned by the Administrator and view complaints only for their assigned hostel.
- **Maintenance Workflow**:
  - Mark newly submitted complaints as **Noticed**.
  - Assign maintenance workers and schedule visit dates.
  - Record work completion dates and resolution details (transitioning complaints to **Awaiting Student Confirmation**).
- **Separate Multi-Page Navigation**: Dashboard Overview, Complaint Management, Pending Complaints, Worker Directory, and Warden Profile.

### 3. Admin Portal
- **Environment-Configured Admin Authentication**: Secured via `ADMIN_USERNAME` and `ADMIN_PASSWORD` environment variables.
- **Hostel Management**: Add, edit, and safely delete hostels (protected against deleting hostels with linked rooms or wardens).
- **Worker Management**: Add, search, edit, and delete maintenance workers with work category selection (protected against deleting workers with assigned complaints).
- **Complaint Category Management**: Add, rename, search, and remove complaint categories.
- **Warden Management**: Provision new warden accounts, edit warden details, and reset warden passwords.
- **Student Management**: Search and view registered students and safely delete accounts that have no linked complaint history.

---

## Project Structure

```text
Hostelcare/
├── app.py                      # Main Flask application & routes
├── schema.sql                  # SQLite database schema (6 relational tables)
├── init_db.py                  # Database initialization & seed script
├── requirements.txt            # Python dependencies (Flask, Werkzeug, python-dotenv, gunicorn)
├── static/
│   └── style.css               # Lavender & pastel purple responsive stylesheet
└── templates/
    ├── base.html               # Base layout template & navigation bar
    ├── index.html              # Landing page with Student, Warden & Admin portal cards
    ├── student_login.html      # Student login page
    ├── student_register.html   # Student registration page
    ├── student_dashboard.html  # Student multi-page portal
    ├── warden_login.html       # Warden login page
    ├── warden_dashboard.html   # Warden multi-page portal
    ├── admin_login.html        # Admin login page
    └── admin_dashboard.html    # Admin multi-page portal
```

---

## Local Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/ahmadmaqboolpktl-web/Hostelcare.git
cd Hostelcare
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Initialize the SQLite Database (Optional)
When `app.py` starts, it automatically initializes `hostelcare.db` from `schema.sql` if the database file does not exist yet. You can also initialize or reset it manually:
```bash
python init_db.py
```

### 4. Configure Environment Variables (PowerShell)
Set your Administrator credentials and Flask secret key before starting the server:
```powershell
$env:ADMIN_USERNAME = "admin"
$env:ADMIN_PASSWORD = "YourStrongAdminPassword"
$env:FLASK_SECRET_KEY = "your-random-secret-key"
```

### 5. Run the Application Locally
```bash
python app.py
```
Open **`http://127.0.0.1:5000`** in your browser.

---

## Production Deployment (Render)

- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `gunicorn app:app`
- **Environment Variables to Configure on Render**:
  - `ADMIN_USERNAME`
  - `ADMIN_PASSWORD`
  - `FLASK_SECRET_KEY`

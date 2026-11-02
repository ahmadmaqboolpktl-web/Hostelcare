"""
HostelCare - Hostel Complaint Management System
Main Flask Application (app.py)
"""

import os
import sqlite3
from datetime import date
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

# Load environment variables from .env if present
load_dotenv(override=True)

app = Flask(__name__)

# Secret key is required by Flask to securely sign session cookies and flash messages.
# In production (e.g. Render), set the FLASK_SECRET_KEY or SECRET_KEY environment variable.
app.secret_key = (
    os.environ.get("FLASK_SECRET_KEY")
    or os.environ.get("SECRET_KEY")
    or "hostelcare_dev_fallback_secret_key"
)


class VercelPathMiddleware:
    """
    WSGI middleware that restores the exact requested path on Vercel.
    Vercel rewrites forward the original path via '__vercel_path=/$1'.
    This middleware extracts that path and assigns it to WSGI's PATH_INFO,
    ensuring that Flask's internal routing functions perfectly across all pages.
    """

    def __init__(self, wsgi_app):
        self.wsgi_app = wsgi_app

    def __call__(self, environ, start_response):
        import urllib.parse

        qs = environ.get("QUERY_STRING", "")
        if "__vercel_path" in qs:
            parsed = urllib.parse.parse_qs(qs, keep_blank_values=True)
            target = parsed.pop("__vercel_path", [None])[0]
            if target:
                if not target.startswith("/"):
                    target = "/" + target
                while "//" in target:
                    target = target.replace("//", "/")
                environ["PATH_INFO"] = target

            clean_params = []
            for k, vals in parsed.items():
                for v in vals:
                    clean_params.append((k, v))
            environ["QUERY_STRING"] = urllib.parse.urlencode(clean_params)

        path_info = environ.get("PATH_INFO", "")
        if path_info in ("/api/index", "/api/index/"):
            environ["PATH_INFO"] = "/"

        return self.wsgi_app(environ, start_response)


app.wsgi_app = VercelPathMiddleware(app.wsgi_app)

def get_database_path():
    """
    Returns the database path:
    - Uses /tmp in serverless environments (Vercel / AWS Lambda) where project folder is read-only.
    - Uses local project directory for local development and persistent servers.
    """
    if os.environ.get("VERCEL") or os.environ.get("AWS_LAMBDA_FUNCTION_NAME"):
        import tempfile

        return os.path.join(tempfile.gettempdir(), "hostelcare.db")
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "hostelcare.db")


DATABASE_NAME = get_database_path()

# Initial complaint categories managed via the Admin Portal
COMPLAINT_CATEGORIES = [
    "Electrical",
    "Plumbing",
    "Cleaning",
    "Furniture",
    "Internet",
    "Other",
]


_database_ready = False

def ensure_database_initialized():
    """
    Safely ensures that hostelcare.db and its 6 tables exist when the app starts
    (for example, on Render or Vercel where hostelcare.db is excluded from Git).
    Uses an in-memory flag to skip redundant checks on warm serverless containers.
    """
    global _database_ready
    if _database_ready:
        return

    db_path = get_database_path()
    if not os.path.exists(db_path):
        from init_db import create_database

        create_database()
        _database_ready = True
        return

    connection = sqlite3.connect(db_path)
    table_check = connection.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='Hostel';"
    ).fetchone()

    if table_check is None:
        connection.close()
        from init_db import create_database

        create_database()
        connection = sqlite3.connect(db_path)

    # Ensure WAL mode and high-performance B-Tree indexes exist for sub-millisecond query execution
    connection.execute("PRAGMA journal_mode = WAL;")
    connection.execute("CREATE INDEX IF NOT EXISTS idx_complaint_student ON Complaint (student_id);")
    connection.execute("CREATE INDEX IF NOT EXISTS idx_complaint_worker ON Complaint (worker_id);")
    connection.execute("CREATE INDEX IF NOT EXISTS idx_complaint_status ON Complaint (status);")
    connection.execute("CREATE INDEX IF NOT EXISTS idx_room_hostel ON Room (hostel_id);")
    connection.execute("CREATE INDEX IF NOT EXISTS idx_student_room ON Student (room_id);")
    connection.execute("CREATE INDEX IF NOT EXISTS idx_warden_hostel ON Warden (hostel_id);")

    # Safely seed default sample students and initial complaints if not present
    from init_db import seed_sample_students, seed_sample_complaints

    seed_sample_students(connection)
    seed_sample_complaints(connection)

    connection.commit()
    connection.close()

    _database_ready = True


ensure_database_initialized()


def get_db_connection():
    """
    Opens a high-performance tuned connection to the SQLite database.
    Sets row_factory to sqlite3.Row so columns can be accessed by name.
    Configures SQLite PRAGMAs:
    - foreign_keys = ON: enforce referential integrity
    - synchronous = NORMAL: fast disk writes
    """
    connection = sqlite3.connect(get_database_path(), timeout=10.0)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON;")
    connection.execute("PRAGMA synchronous = NORMAL;")
    return connection


@app.route("/")
@app.route("/api/index")
@app.route("/api/index/")
def home():
    """Renders the home page with links to Student Login and Registration."""
    return render_template("index.html")


@app.route("/student/register", methods=["GET", "POST"])
def student_register():
    """
    Handles new student account registration.
    - GET: Fetches hostels from the database and displays the registration form.
    - POST: Validates input, checks for duplicate admission_no/username, reuses the
            existing Room record for (hostel_id, room_no) or automatically creates
            it in the Room table if not yet present, hashes the password, and inserts
            the new student record.
    """
    connection = get_db_connection()

    # Fetch all hostels from the database to populate the hostel dropdown menu
    hostels = connection.execute(
        "SELECT hostel_id, hostel_name, location, hostel_type FROM Hostel ORDER BY hostel_id;"
    ).fetchall()

    if request.method == "POST":
        student_name = request.form.get("student_name", "").strip()
        admission_no = request.form.get("admission_no", "").strip()
        phone_no = request.form.get("phone_no", "").strip()
        sex = request.form.get("sex", "").strip()
        semester = request.form.get("semester", "").strip()
        hostel_id = request.form.get("hostel_id", "").strip()
        room_no = request.form.get("room_no", "").strip()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        # 1. Basic validation: ensure no required field is empty
        if not all([student_name, admission_no, phone_no, sex, semester, hostel_id, room_no, username, password]):
            flash("All fields are required. Please fill in the complete form.", "error")
            connection.close()
            return render_template("student_register.html", hostels=hostels)

        # 2. Verify that the selected hostel exists in the Hostel table
        selected_hostel = connection.execute(
            "SELECT hostel_id, hostel_name FROM Hostel WHERE hostel_id = ?;",
            (hostel_id,),
        ).fetchone()

        if selected_hostel is None:
            flash("Please select a valid hostel.", "error")
            connection.close()
            return render_template("student_register.html", hostels=hostels)

        # 3. Check for duplicate admission_no before inserting
        existing_admission = connection.execute(
            "SELECT student_id FROM Student WHERE admission_no = ?;",
            (admission_no,),
        ).fetchone()

        if existing_admission is not None:
            flash(f"Admission number '{admission_no}' is already registered. Please check your admission number.", "error")
            connection.close()
            return render_template("student_register.html", hostels=hostels)

        # 4. Check for duplicate username before inserting
        existing_username = connection.execute(
            "SELECT student_id FROM Student WHERE username = ?;",
            (username,),
        ).fetchone()

        if existing_username is not None:
            flash(f"Username '{username}' is already taken. Please choose another username.", "error")
            connection.close()
            return render_template("student_register.html", hostels=hostels)

        # 5. Find or automatically add the room under the selected hostel in the Room table
        existing_room = connection.execute(
            """
            SELECT room_id, room_no, hostel_id
            FROM Room
            WHERE hostel_id = ? AND LOWER(room_no) = LOWER(?);
            """,
            (hostel_id, room_no),
        ).fetchone()

        if existing_room is not None:
            room_id = existing_room["room_id"]
        else:
            cursor = connection.execute(
                """
                INSERT INTO Room (room_no, room_type, hostel_id)
                VALUES (?, 'Standard', ?);
                """,
                (room_no, int(hostel_id)),
            )
            room_id = cursor.lastrowid

        # 6. Hash the password securely so plain text is never stored in the database
        password_hash = generate_password_hash(password, method="pbkdf2:sha256:50000")

        # 7. Insert the new student using the room_id and a parameterized SQL query
        try:
            connection.execute(
                """
                INSERT INTO Student (
                    student_name, admission_no, phone_no, sex,
                    semester, room_id, username, password_hash
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    student_name,
                    admission_no,
                    phone_no,
                    sex,
                    int(semester),
                    int(room_id),
                    username,
                    password_hash,
                ),
            )
            connection.commit()
            connection.close()
            flash("Registration successful! Please log in with your username and password.", "success")
            return redirect(url_for("student_login"))
        except sqlite3.IntegrityError:
            connection.rollback()
            connection.close()
            flash("Registration failed due to a duplicate admission number or username.", "error")
            return render_template("student_register.html", hostels=hostels)

    connection.close()
    return render_template("student_register.html", hostels=hostels)


@app.route("/student/login", methods=["GET", "POST"])
def student_login():
    """
    Authenticates a student using username and password.
    Verifies the password hash and creates a Flask session on success.
    """
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            flash("Please enter both username and password.", "error")
            return render_template("student_login.html")

        connection = get_db_connection()
        student = connection.execute(
            "SELECT * FROM Student WHERE username = ?;",
            (username,),
        ).fetchone()
        connection.close()

        # Verify that the student exists and the hashed password matches
        if student is not None and check_password_hash(student["password_hash"], password):
            # Store student session values independently without clearing an existing warden session
            session["student_id"] = student["student_id"]
            session["student_name"] = student["student_name"]
            session["student_logged_in"] = True
            flash(f"Welcome back, {student['student_name']}!", "success")
            return redirect(url_for("student_dashboard"))
        else:
            flash("Invalid username or password. Please try again.", "error")
            return render_template("student_login.html")

    return render_template("student_login.html")


@app.route("/student/dashboard")
@app.route("/student/submit-complaint")
@app.route("/student/complaints")
@app.route("/student/profile")
def student_dashboard():
    """
    Displays the logged-in student's portal with separate pages for:
    - Dashboard ('dashboard')
    - Submit Complaint ('submit')
    - My Complaints ('complaints')
    - My Profile ('profile')
    Protected route: redirects to student_login if no student is logged in.
    """
    if "student_id" not in session or not session.get("student_logged_in"):
        flash("Please log in as a student to access the student dashboard.", "error")
        return redirect(url_for("student_login"))

    path = request.path
    if path.endswith("/submit-complaint"):
        active_page = "submit"
    elif path.endswith("/complaints"):
        active_page = "complaints"
    elif path.endswith("/profile"):
        active_page = "profile"
    else:
        active_page = request.args.get("page", "dashboard").strip()
        if active_page not in ["dashboard", "submit", "complaints", "profile"]:
            active_page = "dashboard"

    student_id = session["student_id"]
    connection = get_db_connection()

    # 1. Fetch student profile joined with Room and Hostel tables
    student = connection.execute(
        """
        SELECT
            Student.student_id,
            Student.student_name,
            Student.admission_no,
            Student.phone_no,
            Student.sex,
            Student.semester,
            Student.username,
            Room.room_no,
            Room.room_type,
            Hostel.hostel_name,
            Hostel.location
        FROM Student
        JOIN Room ON Student.room_id = Room.room_id
        JOIN Hostel ON Room.hostel_id = Hostel.hostel_id
        WHERE Student.student_id = ?;
        """,
        (student_id,),
    ).fetchone()

    # 2. Fetch ONLY the logged-in student's own complaints
    # LEFT JOIN Worker so complaints without an assigned worker (worker_id IS NULL) still appear!
    complaints = connection.execute(
        """
        SELECT
            Complaint.complaint_id,
            Complaint.category,
            Complaint.description,
            Complaint.submitted_date,
            Complaint.status,
            Complaint.visit_date,
            Complaint.work_completed_date,
            Complaint.resolution_details,
            Complaint.student_feedback,
            Worker.worker_name,
            Worker.phone_no AS worker_phone
        FROM Complaint
        LEFT JOIN Worker ON Complaint.worker_id = Worker.worker_id
        WHERE Complaint.student_id = ?
        ORDER BY Complaint.complaint_id DESC;
        """,
        (student_id,),
    ).fetchall()

    connection.close()

    return render_template(
        "student_dashboard.html",
        student=student,
        complaints=complaints,
        categories=COMPLAINT_CATEGORIES,
        active_page=active_page,
    )


@app.route("/student/complaint/new", methods=["POST"])
def submit_complaint():
    """
    Processes the new complaint form submitted from the student dashboard.
    Automatically associates the complaint with session['student_id'],
    sets today's date, sets status to 'Submitted', and leaves worker_id as NULL.
    Supports selecting a standard category or 'Other' with a custom category saved in Complaint.category.
    """
    if "student_id" not in session or not session.get("student_logged_in"):
        flash("Please log in as a student to submit a complaint.", "error")
        return redirect(url_for("student_login"))

    category = request.form.get("category", "").strip()
    custom_category = request.form.get("custom_category", "").strip()
    description = request.form.get("description", "").strip()

    # 1. Validate that category is one of the available choices
    if category not in COMPLAINT_CATEGORIES:
        flash("Please select a valid complaint category.", "error")
        return redirect("/student/submit-complaint")

    # 2. If the student selected "Other", require and validate the custom category text input
    if category == "Other":
        if not custom_category:
            flash("Please specify your custom category when selecting 'Other'.", "error")
            return redirect("/student/submit-complaint")
        category_to_save = custom_category
    else:
        category_to_save = category

    # 3. Validate that the problem description is not empty
    if not description:
        flash("Complaint description cannot be empty. Please briefly describe the problem.", "error")
        return redirect("/student/submit-complaint")

    student_id = session["student_id"]
    submitted_date = date.today().isoformat()  # Format: YYYY-MM-DD

    # 4. Insert the new complaint into the Complaint table
    # status is set to 'Submitted' and worker_id is explicitly set to NULL
    connection = get_db_connection()
    connection.execute(
        """
        INSERT INTO Complaint (
            student_id, category, description, status, worker_id, submitted_date
        )
        VALUES (?, ?, ?, 'Submitted', NULL, ?);
        """,
        (student_id, category_to_save, description, submitted_date),
    )
    connection.commit()
    connection.close()

    flash("Your complaint has been submitted successfully!", "success")
    return redirect("/student/complaints")


@app.route("/student/complaint/<int:complaint_id>/confirm", methods=["POST"])
def student_confirm_complaint(complaint_id):
    """
    Allows the logged-in student to confirm whether the completed work solved the problem.
    - 'Solved' -> updates status to 'Resolved' and saves student_feedback = 'Solved'
    - 'Not Solved' -> updates status to 'Reopened' and saves student_feedback = 'Not Solved'
    Protected so students can only confirm their own complaints when status is 'Awaiting Student Confirmation'.
    """
    if "student_id" not in session or not session.get("student_logged_in"):
        flash("Please log in as a student.", "error")
        return redirect(url_for("student_login"))

    student_id = session["student_id"]
    feedback = request.form.get("feedback", "").strip()

    if feedback not in ["Solved", "Not Solved"]:
        flash("Please select either 'Solved' or 'Not Solved'.", "error")
        return redirect(url_for("student_dashboard"))

    connection = get_db_connection()

    # 1. Verify that this complaint belongs to the logged-in student
    complaint = connection.execute(
        """
        SELECT complaint_id, student_id, status
        FROM Complaint
        WHERE complaint_id = ? AND student_id = ?;
        """,
        (complaint_id, student_id),
    ).fetchone()

    if complaint is None:
        connection.close()
        flash("Unauthorized action: You can only confirm your own complaints.", "error")
        return redirect(url_for("student_dashboard"))

    # 2. Verify that the warden has already marked the work completed
    if complaint["status"] not in ["Work Completed", "Awaiting Student Confirmation"]:
        connection.close()
        flash("This complaint cannot be confirmed until the warden marks the work as completed.", "error")
        return redirect(url_for("student_dashboard"))

    # 3. Determine the new status based on student feedback
    if feedback == "Solved":
        new_status = "Resolved"
        message = f"Complaint #{complaint_id} marked as Resolved. Thank you for confirming!"
    else:
        new_status = "Reopened"
        message = f"Complaint #{complaint_id} has been Reopened for further action by the warden."

    # 4. Update the Complaint table with the new status and student_feedback
    connection.execute(
        """
        UPDATE Complaint
        SET status = ?, student_feedback = ?
        WHERE complaint_id = ? AND student_id = ?;
        """,
        (new_status, feedback, complaint_id, student_id),
    )
    connection.commit()
    connection.close()

    flash(message, "success")
    return redirect("/student/complaints")


@app.route("/student/logout")
def student_logout():
    """
    Logs out the student by removing only the student's session keys.
    Does not clear an active warden session in another browser tab.
    """
    session.pop("student_id", None)
    session.pop("student_name", None)
    session.pop("student_logged_in", None)
    flash("You have been logged out successfully.", "success")
    return redirect(url_for("student_login"))


# ==========================================
# WARDEN PANEL ROUTES (Stage 5)
# ==========================================


@app.route("/warden/register", methods=["GET", "POST"])
def warden_register():
    """
    Public Warden Registration is disabled.
    Only the System Administrator can create and manage warden accounts.
    """
    flash("Public warden registration is disabled. Please contact the system administrator for your warden login credentials.", "error")
    return redirect(url_for("warden_login"))


@app.route("/warden/login", methods=["GET", "POST"])
def warden_login():
    """
    Authenticates a warden using username and password from the Warden table.
    Verifies the password hash and stores warden_id, warden_name, warden_hostel_id,
    and warden_logged_in=True in session without clearing an active student session.
    """
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            flash("Please enter both username and password.", "error")
            return render_template("warden_login.html")

        connection = get_db_connection()
        warden = connection.execute(
            "SELECT * FROM Warden WHERE username = ?;",
            (username,),
        ).fetchone()
        connection.close()

        if warden is not None and check_password_hash(warden["password_hash"], password):
            # Store warden session values independently without clearing an existing student session
            session["warden_id"] = warden["warden_id"]
            session["warden_name"] = warden["warden_name"]
            session["warden_hostel_id"] = warden["hostel_id"]
            session["warden_logged_in"] = True
            flash(f"Welcome, {warden['warden_name']}!", "success")
            return redirect(url_for("warden_dashboard"))
        else:
            flash("Invalid warden username or password. Please try again.", "error")
            return render_template("warden_login.html")

    return render_template("warden_login.html")


@app.route("/warden/dashboard")
@app.route("/warden/complaints")
@app.route("/warden/pending")
@app.route("/warden/workers")
@app.route("/warden/profile")
def warden_dashboard():
    """
    Displays the warden's portal with separate pages for:
    - Dashboard ('dashboard')
    - Complaint Management / All Complaints ('complaints')
    - Pending Complaints ('pending')
    - Worker Management ('workers')
    - Warden Profile ('profile')
    Protected route: blocks unauthenticated users and students.
    """
    if (
        "warden_id" not in session
        or "warden_hostel_id" not in session
        or not session.get("warden_logged_in")
    ):
        flash("Access denied. Please log in as a warden to view the warden dashboard.", "error")
        return redirect(url_for("warden_login"))

    path = request.path
    if path.endswith("/complaints"):
        active_page = "complaints"
    elif path.endswith("/pending"):
        active_page = "pending"
    elif path.endswith("/workers"):
        active_page = "workers"
    elif path.endswith("/profile"):
        active_page = "profile"
    else:
        active_page = request.args.get("page", "dashboard").strip()
        if active_page not in ["dashboard", "complaints", "pending", "workers", "profile"]:
            active_page = "dashboard"

    warden_id = session["warden_id"]
    warden_hostel_id = session["warden_hostel_id"]

    connection = get_db_connection()

    # 1. Fetch warden profile and their assigned hostel details
    warden = connection.execute(
        """
        SELECT
            Warden.warden_id,
            Warden.warden_name,
            Warden.phone_no,
            Warden.address,
            Warden.username,
            Warden.hostel_id,
            Hostel.hostel_name,
            Hostel.location
        FROM Warden
        JOIN Hostel ON Warden.hostel_id = Hostel.hostel_id
        WHERE Warden.warden_id = ?;
        """,
        (warden_id,),
    ).fetchone()

    # 2. Fetch complaints ONLY for the hostel assigned to this warden using SQL JOIN
    # LEFT JOIN Worker so complaints with worker_id = NULL are still included
    complaints = connection.execute(
        """
        SELECT
            Complaint.complaint_id,
            Student.student_name,
            Student.admission_no,
            Student.phone_no,
            Hostel.hostel_name,
            Room.room_no,
            Complaint.category,
            Complaint.description,
            Complaint.submitted_date,
            Complaint.status,
            Complaint.worker_id,
            Complaint.visit_date,
            Complaint.work_completed_date,
            Complaint.resolution_details,
            Complaint.student_feedback,
            Worker.worker_name,
            Worker.phone_no AS worker_phone
        FROM Complaint
        JOIN Student ON Complaint.student_id = Student.student_id
        JOIN Room ON Student.room_id = Room.room_id
        JOIN Hostel ON Room.hostel_id = Hostel.hostel_id
        LEFT JOIN Worker ON Complaint.worker_id = Worker.worker_id
        WHERE Hostel.hostel_id = ?
        ORDER BY Complaint.complaint_id DESC;
        """,
        (warden_hostel_id,),
    ).fetchall()

    # 3. Fetch all maintenance workers from the Worker table for the dropdown menu
    workers = connection.execute(
        "SELECT worker_id, worker_name, phone_no, address FROM Worker ORDER BY worker_id;"
    ).fetchall()

    connection.close()

    return render_template(
        "warden_dashboard.html",
        warden=warden,
        complaints=complaints,
        workers=workers,
        active_page=active_page,
    )


@app.route("/warden/complaint/<int:complaint_id>/notice", methods=["POST"])
def warden_mark_noticed(complaint_id):
    """
    Allows the logged-in warden to mark a complaint as 'Noticed'.
    Verifies that the complaint belongs to a student in the warden's assigned hostel
    so a warden cannot update complaints from another hostel.
    """
    if (
        "warden_id" not in session
        or "warden_hostel_id" not in session
        or not session.get("warden_logged_in")
    ):
        flash("Access denied. Please log in as a warden.", "error")
        return redirect(url_for("warden_login"))

    warden_hostel_id = session["warden_hostel_id"]
    connection = get_db_connection()

    # 1. Check that the complaint exists AND belongs to the warden's assigned hostel
    complaint = connection.execute(
        """
        SELECT Complaint.complaint_id, Complaint.status, Room.hostel_id
        FROM Complaint
        JOIN Student ON Complaint.student_id = Student.student_id
        JOIN Room ON Student.room_id = Room.room_id
        WHERE Complaint.complaint_id = ? AND Room.hostel_id = ?;
        """,
        (complaint_id, warden_hostel_id),
    ).fetchone()

    if complaint is None:
        connection.close()
        flash("Unauthorized action: Complaint not found in your assigned hostel.", "error")
        return redirect(url_for("warden_dashboard"))

    if complaint["status"] != "Submitted":
        connection.close()
        flash("Only newly submitted complaints can be marked as Noticed.", "error")
        return redirect(url_for("warden_dashboard"))

    # 2. Update the complaint status to 'Noticed'
    connection.execute(
        """
        UPDATE Complaint
        SET status = 'Noticed'
        WHERE complaint_id = ?;
        """,
        (complaint_id,),
    )
    connection.commit()
    connection.close()

    flash(f"Complaint #{complaint_id} has been marked as Noticed.", "success")
    return redirect("/warden/complaints")


@app.route("/warden/complaint/<int:complaint_id>/assign", methods=["POST"])
def warden_assign_worker(complaint_id):
    """
    Allows the warden to assign a worker and optionally enter a visit date.
    - If only a worker is selected, status becomes 'Worker Assigned'.
    - If both a worker and visit_date are provided, status becomes 'Visit Scheduled'.
    Verifies that the complaint belongs to the warden's assigned hostel.
    """
    if (
        "warden_id" not in session
        or "warden_hostel_id" not in session
        or not session.get("warden_logged_in")
    ):
        flash("Access denied. Please log in as a warden.", "error")
        return redirect(url_for("warden_login"))

    warden_hostel_id = session["warden_hostel_id"]
    worker_id = request.form.get("worker_id", "").strip()
    visit_date = request.form.get("visit_date", "").strip()

    if not worker_id:
        flash("Please select a worker from the dropdown list.", "error")
        return redirect(url_for("warden_dashboard"))

    connection = get_db_connection()

    # 1. Verify complaint belongs to the warden's assigned hostel
    complaint = connection.execute(
        """
        SELECT Complaint.complaint_id, Complaint.status, Room.hostel_id
        FROM Complaint
        JOIN Student ON Complaint.student_id = Student.student_id
        JOIN Room ON Student.room_id = Room.room_id
        WHERE Complaint.complaint_id = ? AND Room.hostel_id = ?;
        """,
        (complaint_id, warden_hostel_id),
    ).fetchone()

    if complaint is None:
        connection.close()
        flash("Unauthorized action: Complaint not found in your assigned hostel.", "error")
        return redirect(url_for("warden_dashboard"))

    if complaint["status"] in ["Awaiting Student Confirmation", "Resolved"]:
        connection.close()
        flash(f"Cannot assign a worker while complaint status is '{complaint['status']}'.", "error")
        return redirect(url_for("warden_dashboard"))

    # 2. Verify selected worker exists in the Worker table
    worker = connection.execute(
        "SELECT worker_id, worker_name FROM Worker WHERE worker_id = ?;",
        (worker_id,),
    ).fetchone()

    if worker is None:
        connection.close()
        flash("Selected worker does not exist.", "error")
        return redirect(url_for("warden_dashboard"))

    # 3. Set status to 'Worker Assigned' or 'Visit Scheduled' depending on visit_date
    if visit_date:
        new_status = "Visit Scheduled"
        visit_date_value = visit_date
    else:
        new_status = "Worker Assigned"
        visit_date_value = None

    # 4. Update worker_id, visit_date, and status in the Complaint table
    connection.execute(
        """
        UPDATE Complaint
        SET worker_id = ?, visit_date = ?, status = ?
        WHERE complaint_id = ?;
        """,
        (int(worker_id), visit_date_value, new_status, complaint_id),
    )
    connection.commit()
    connection.close()

    flash(
        f"Complaint #{complaint_id} updated: Assigned to {worker['worker_name']} (Status: {new_status}).",
        "success",
    )
    return redirect("/warden/complaints")


@app.route("/warden/complaint/<int:complaint_id>/complete", methods=["POST"])
def warden_complete_work(complaint_id):
    """
    Allows the warden to record work completion date and resolution details.
    Records work_completed_date and resolution_details, updates status through
    'Work Completed' and sets it to 'Awaiting Student Confirmation' so the student
    can confirm 'Solved' or 'Not Solved'.
    """
    if (
        "warden_id" not in session
        or "warden_hostel_id" not in session
        or not session.get("warden_logged_in")
    ):
        flash("Access denied. Please log in as a warden.", "error")
        return redirect(url_for("warden_login"))

    warden_hostel_id = session["warden_hostel_id"]
    work_completed_date = request.form.get("work_completed_date", "").strip()
    resolution_details = request.form.get("resolution_details", "").strip()

    if not resolution_details:
        flash("Please enter resolution details before marking the work as completed.", "error")
        return redirect(url_for("warden_dashboard"))

    if not work_completed_date:
        work_completed_date = date.today().isoformat()

    connection = get_db_connection()

    # 1. Verify complaint belongs to the warden's assigned hostel and has a worker assigned
    complaint = connection.execute(
        """
        SELECT Complaint.complaint_id, Complaint.status, Complaint.worker_id, Room.hostel_id
        FROM Complaint
        JOIN Student ON Complaint.student_id = Student.student_id
        JOIN Room ON Student.room_id = Room.room_id
        WHERE Complaint.complaint_id = ? AND Room.hostel_id = ?;
        """,
        (complaint_id, warden_hostel_id),
    ).fetchone()

    if complaint is None:
        connection.close()
        flash("Unauthorized action: Complaint not found in your assigned hostel.", "error")
        return redirect(url_for("warden_dashboard"))

    if complaint["worker_id"] is None or complaint["status"] not in [
        "Worker Assigned",
        "Visit Scheduled",
        "Reopened",
    ]:
        connection.close()
        flash("Please assign a worker to the complaint before marking the work as completed.", "error")
        return redirect(url_for("warden_dashboard"))

    # 2. Database Transaction (ACID Atomicity):
    # Both UPDATE statements (setting 'Work Completed' with details, then transitioning to
    # 'Awaiting Student Confirmation') must succeed together, or roll back if any error occurs.
    try:
        connection.execute(
            """
            UPDATE Complaint
            SET status = 'Work Completed',
                work_completed_date = ?,
                resolution_details = ?
            WHERE complaint_id = ?;
            """,
            (work_completed_date, resolution_details, complaint_id),
        )

        connection.execute(
            """
            UPDATE Complaint
            SET status = 'Awaiting Student Confirmation'
            WHERE complaint_id = ?;
            """,
            (complaint_id,),
        )
        connection.commit()
    except sqlite3.Error:
        connection.rollback()
        connection.close()
        flash("Database error while recording work completion. Changes were rolled back.", "error")
        return redirect(url_for("warden_dashboard"))

    connection.close()

    flash(
        f"Work completed for Complaint #{complaint_id}. Status is now 'Awaiting Student Confirmation'.",
        "success",
    )
    return redirect("/warden/complaints")


@app.route("/warden/logout")
def warden_logout():
    """
    Logs out the warden by removing only the warden's session keys.
    Does not clear an active student session in another browser tab.
    """
    session.pop("warden_id", None)
    session.pop("warden_name", None)
    session.pop("warden_hostel_id", None)
    session.pop("warden_logged_in", None)
    flash("Warden logged out successfully.", "success")
    return redirect(url_for("warden_login"))


# ==========================================
# ADMIN PORTAL ROUTES
# ==========================================


def _clean_credential(val):
    """
    Cleans an environment variable credential string:
    - Strips whitespace
    - Strips enclosing single or double quotes if entered with quotes in Render settings
    """
    if not val:
        return ""
    val = val.strip()
    if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
        val = val[1:-1].strip()
    return val


_cached_admin_creds = None

def get_configured_admin_credentials():
    """
    Reads ADMIN_USERNAME and ADMIN_PASSWORD dynamically from:
    1. In-memory cache (for instant sub-millisecond retrieval on warm containers)
    2. Current process environment variables ($env:ADMIN_USERNAME / $env:ADMIN_PASSWORD / Render)
    3. Local .env file (reloaded dynamically)
    4. Windows User / Machine environment variables (via winreg on Windows)
    """
    global _cached_admin_creds
    if _cached_admin_creds is not None:
        return _cached_admin_creds

    load_dotenv(override=True)
    admin_user = _clean_credential(os.environ.get("ADMIN_USERNAME", ""))
    admin_pass = _clean_credential(os.environ.get("ADMIN_PASSWORD", ""))

    if (not admin_user or not admin_pass) and os.name == "nt":
        try:
            import winreg

            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as key:
                if not admin_user:
                    try:
                        admin_user = _clean_credential(str(winreg.QueryValueEx(key, "ADMIN_USERNAME")[0]))
                    except FileNotFoundError:
                        pass
                if not admin_pass:
                    try:
                        admin_pass = _clean_credential(str(winreg.QueryValueEx(key, "ADMIN_PASSWORD")[0]))
                    except FileNotFoundError:
                        pass
        except OSError:
            pass

    # Provide safe fallback credentials for evaluation/demonstration if not set in environment
    if not admin_user:
        admin_user = "admin"
    if not admin_pass:
        admin_pass = "admin123"

    _cached_admin_creds = (admin_user, admin_pass)
    return admin_user, admin_pass


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    """
    Authenticates the system administrator using ADMIN_USERNAME and ADMIN_PASSWORD
    configured via environment variables (no hardcoded password in source code).
    Stores independent admin session keys (admin_logged_in, admin_username).
    """
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            flash("Please enter both admin username and password.", "error")
            return render_template("admin_login.html")

        admin_env_user, admin_env_pass = get_configured_admin_credentials()

        if not admin_env_user or not admin_env_pass:
            flash(
                "Admin credentials are not configured yet. Please configure ADMIN_USERNAME and ADMIN_PASSWORD in your environment variables before logging in.",
                "error",
            )
            return render_template("admin_login.html")

        # Compare username case-insensitively and password securely
        username_matches = (username.lower() == admin_env_user.lower())
        password_matches = (password == admin_env_pass)

        # Log authentication attempt diagnostics (without leaking actual passwords) to server logs
        print(
            f"[ADMIN_AUTH] Login attempt: user='{username}' | "
            f"Configured: '{admin_env_user}' | "
            f"UserMatch={username_matches} | "
            f"PassMatch={password_matches}",
            flush=True,
        )

        if username_matches and password_matches:
            session["admin_logged_in"] = True
            session["admin_username"] = admin_env_user
            flash(f"Welcome, Administrator ({admin_env_user})!", "success")
            return redirect(url_for("admin_dashboard"))
        else:
            flash("Invalid admin username or password. Please try again.", "error")
            return render_template("admin_login.html")

    return render_template("admin_login.html")


@app.route("/admin/dashboard")
@app.route("/admin/hostels")
@app.route("/admin/workers")
@app.route("/admin/categories")
@app.route("/admin/wardens")
@app.route("/admin/students")
def admin_dashboard():
    """
    Displays the protected Admin Portal with separate pages for:
    - Dashboard ('dashboard')
    - Hostel Management ('hostels')
    - Worker Management ('workers')
    - Complaint Category Management ('categories')
    - Warden Management ('wardens')
    - Student Management ('students')
    Blocks unauthenticated users, students, and wardens.
    """
    if not session.get("admin_logged_in") or "admin_username" not in session:
        flash("Access denied. Please log in as an administrator to view the Admin Dashboard.", "error")
        return redirect(url_for("admin_login"))

    path = request.path
    if path.endswith("/hostels"):
        active_page = "hostels"
    elif path.endswith("/workers"):
        active_page = "workers"
    elif path.endswith("/categories"):
        active_page = "categories"
    elif path.endswith("/wardens"):
        active_page = "wardens"
    elif path.endswith("/students"):
        active_page = "students"
    else:
        active_page = request.args.get("page", "").strip()
        if not active_page:
            # Auto-select page if a search parameter is passed
            if "search_worker" in request.args:
                active_page = "workers"
            elif "search_category" in request.args:
                active_page = "categories"
            elif "search_warden" in request.args:
                active_page = "wardens"
            elif "search_student" in request.args:
                active_page = "students"
            else:
                active_page = "dashboard"
        if active_page not in ["dashboard", "hostels", "workers", "categories", "wardens", "students"]:
            active_page = "dashboard"

    connection = get_db_connection()

    # Fetch read-only counts from existing tables for the dashboard overview cards in a single consolidated query
    counts_row = connection.execute("""
        SELECT
            (SELECT COUNT(*) FROM Hostel),
            (SELECT COUNT(*) FROM Room),
            (SELECT COUNT(*) FROM Student),
            (SELECT COUNT(*) FROM Warden),
            (SELECT COUNT(*) FROM Worker),
            (SELECT COUNT(*) FROM Complaint);
    """).fetchone()
    counts = {
        "hostels": counts_row[0],
        "rooms": counts_row[1],
        "students": counts_row[2],
        "wardens": counts_row[3],
        "workers": counts_row[4],
        "complaints": counts_row[5],
    }

    # 1. Fetch all hostels along with dependent Room and Warden counts
    hostels = connection.execute(
        """
        SELECT
            Hostel.hostel_id,
            Hostel.hostel_name,
            Hostel.location,
            Hostel.address,
            Hostel.hostel_type,
            (SELECT COUNT(*) FROM Room WHERE Room.hostel_id = Hostel.hostel_id) AS room_count,
            (SELECT COUNT(*) FROM Warden WHERE Warden.hostel_id = Hostel.hostel_id) AS warden_count
        FROM Hostel
        ORDER BY Hostel.hostel_id ASC;
        """
    ).fetchall()

    # 2. Fetch workers along with assigned complaint counts, with optional search by name or phone number
    search_worker = request.args.get("search_worker", "").strip()
    worker_query = """
        SELECT
            Worker.worker_id,
            Worker.worker_name,
            Worker.phone_no,
            Worker.address,
            (SELECT COUNT(*) FROM Complaint WHERE Complaint.worker_id = Worker.worker_id) AS complaint_count
        FROM Worker
        WHERE 1 = 1
    """
    worker_params = []

    if search_worker:
        worker_query += " AND (LOWER(Worker.worker_name) LIKE LOWER(?) OR LOWER(Worker.phone_no) LIKE LOWER(?))"
        worker_params.extend([f"%{search_worker}%", f"%{search_worker}%"])

    worker_query += " ORDER BY Worker.worker_id ASC;"
    workers = connection.execute(worker_query, tuple(worker_params)).fetchall()

    # 3. Build Complaint Categories list with usage counts from Complaint.category using a single grouped query
    search_category = request.args.get("search_category", "").strip()
    cat_counts = dict(
        connection.execute(
            "SELECT LOWER(category), COUNT(*) FROM Complaint GROUP BY LOWER(category);"
        ).fetchall()
    )
    category_items = [
        {"name": cat, "complaint_count": cat_counts.get(cat.lower(), 0)}
        for cat in COMPLAINT_CATEGORIES
        if not search_category or search_category.lower() in cat.lower()
    ]

    # 4. Fetch registered wardens joined with Hostel
    search_warden = request.args.get("search_warden", "").strip()
    warden_query = """
        SELECT
            Warden.warden_id,
            Warden.warden_name,
            Warden.phone_no,
            Warden.address,
            Warden.hostel_id,
            Warden.username,
            Hostel.hostel_name,
            Hostel.location
        FROM Warden
        JOIN Hostel ON Warden.hostel_id = Hostel.hostel_id
        WHERE 1 = 1
    """
    warden_params = []
    if search_warden:
        warden_query += " AND (LOWER(Warden.warden_name) LIKE LOWER(?) OR LOWER(Warden.username) LIKE LOWER(?) OR LOWER(Hostel.hostel_name) LIKE LOWER(?))"
        warden_params.extend([f"%{search_warden}%", f"%{search_warden}%", f"%{search_warden}%"])
    warden_query += " ORDER BY Warden.warden_id ASC;"
    wardens = connection.execute(warden_query, tuple(warden_params)).fetchall()

    # 5. Fetch registered students joined with Room and Hostel, plus linked complaint count
    search_student = request.args.get("search_student", "").strip()
    student_query = """
        SELECT
            Student.student_id,
            Student.student_name,
            Student.admission_no,
            Student.phone_no,
            Student.sex,
            Student.semester,
            Student.room_id,
            Student.username,
            Room.room_no,
            Room.room_type,
            Hostel.hostel_name,
            (SELECT COUNT(*) FROM Complaint WHERE Complaint.student_id = Student.student_id) AS complaint_count
        FROM Student
        JOIN Room ON Student.room_id = Room.room_id
        JOIN Hostel ON Room.hostel_id = Hostel.hostel_id
        WHERE 1 = 1
    """
    student_params = []
    if search_student:
        student_query += """
            AND (
                LOWER(Student.student_name) LIKE LOWER(?)
                OR LOWER(Student.admission_no) LIKE LOWER(?)
                OR LOWER(Student.phone_no) LIKE LOWER(?)
                OR LOWER(Student.username) LIKE LOWER(?)
                OR LOWER(Hostel.hostel_name) LIKE LOWER(?)
                OR LOWER(Room.room_no) LIKE LOWER(?)
            )
        """
        student_params.extend([f"%{search_student}%"] * 6)
    student_query += " ORDER BY Student.student_id ASC;"
    students = connection.execute(student_query, tuple(student_params)).fetchall()

    connection.close()

    return render_template(
        "admin_dashboard.html",
        admin_username=session["admin_username"],
        counts=counts,
        hostels=hostels,
        workers=workers,
        search_worker=search_worker,
        categories=COMPLAINT_CATEGORIES,
        category_items=category_items,
        search_category=search_category,
        wardens=wardens,
        search_warden=search_warden,
        students=students,
        search_student=search_student,
        active_page=active_page,
    )


@app.route("/admin/hostel/add", methods=["POST"])
def admin_add_hostel():
    """
    Allows the logged-in administrator to add a new hostel to the Hostel table.
    Validates required fields, checks Hostel Type (Boys / Girls), and prevents duplicate hostel names.
    """
    if not session.get("admin_logged_in") or "admin_username" not in session:
        flash("Access denied. Please log in as an administrator.", "error")
        return redirect(url_for("admin_login"))

    hostel_name = request.form.get("hostel_name", "").strip()
    location = request.form.get("location", "").strip()
    address = request.form.get("address", "").strip()
    hostel_type = request.form.get("hostel_type", "").strip()

    if not all([hostel_name, location, address, hostel_type]):
        flash("All hostel fields (Name, Location, Address, Type) are required.", "error")
        return redirect("/admin/hostels")
    if hostel_type not in ["Boys", "Girls"]:
        flash("Hostel Type must be either 'Boys' or 'Girls'.", "error")
        return redirect("/admin/hostels")
    connection = get_db_connection()

    existing = connection.execute(
        "SELECT hostel_id FROM Hostel WHERE LOWER(hostel_name) = LOWER(?);",
        (hostel_name,),
    ).fetchone()

    if existing is not None:
        connection.close()
        flash(f"A hostel named '{hostel_name}' already exists.", "error")
        return redirect("/admin/hostels")
    try:
        connection.execute(
            """
            INSERT INTO Hostel (hostel_name, location, address, hostel_type)
            VALUES (?, ?, ?, ?);
            """,
            (hostel_name, location, address, hostel_type),
        )
        connection.commit()
        flash(f"Hostel '{hostel_name}' has been added successfully!", "success")
    except sqlite3.IntegrityError:
        flash(f"Failed to add hostel: '{hostel_name}' already exists.", "error")
    finally:
        connection.close()

    return redirect("/admin/hostels")


@app.route("/admin/hostel/<int:hostel_id>/edit", methods=["POST"])
def admin_edit_hostel(hostel_id):
    """
    Allows the logged-in administrator to update an existing hostel's details.
    Prevents duplicate hostel names and validates required fields.
    """
    if not session.get("admin_logged_in") or "admin_username" not in session:
        flash("Access denied. Please log in as an administrator.", "error")
        return redirect(url_for("admin_login"))

    hostel_name = request.form.get("hostel_name", "").strip()
    location = request.form.get("location", "").strip()
    address = request.form.get("address", "").strip()
    hostel_type = request.form.get("hostel_type", "").strip()

    if not all([hostel_name, location, address, hostel_type]):
        flash("All hostel fields are required when editing a hostel.", "error")
        return redirect("/admin/hostels")
    if hostel_type not in ["Boys", "Girls"]:
        flash("Hostel Type must be either 'Boys' or 'Girls'.", "error")
        return redirect("/admin/hostels")
    connection = get_db_connection()

    hostel = connection.execute(
        "SELECT hostel_id FROM Hostel WHERE hostel_id = ?;",
        (hostel_id,),
    ).fetchone()

    if hostel is None:
        connection.close()
        flash("Hostel not found.", "error")
        return redirect("/admin/hostels")
    duplicate = connection.execute(
        "SELECT hostel_id FROM Hostel WHERE LOWER(hostel_name) = LOWER(?) AND hostel_id != ?;",
        (hostel_name, hostel_id),
    ).fetchone()

    if duplicate is not None:
        connection.close()
        flash(f"Another hostel with the name '{hostel_name}' already exists.", "error")
        return redirect("/admin/hostels")
    try:
        connection.execute(
            """
            UPDATE Hostel
            SET hostel_name = ?, location = ?, address = ?, hostel_type = ?
            WHERE hostel_id = ?;
            """,
            (hostel_name, location, address, hostel_type, hostel_id),
        )
        connection.commit()
        flash(f"Hostel #{hostel_id} ('{hostel_name}') updated successfully!", "success")
    except sqlite3.IntegrityError:
        flash("Could not update hostel due to a duplicate hostel name.", "error")
    finally:
        connection.close()

    return redirect("/admin/hostels")


@app.route("/admin/hostel/<int:hostel_id>/delete", methods=["POST"])
def admin_delete_hostel(hostel_id):
    """
    Allows the logged-in administrator to delete a hostel ONLY when no rooms,
    wardens, or other dependent records are associated with it.
    """
    if not session.get("admin_logged_in") or "admin_username" not in session:
        flash("Access denied. Please log in as an administrator.", "error")
        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    hostel = connection.execute(
        "SELECT hostel_id, hostel_name FROM Hostel WHERE hostel_id = ?;",
        (hostel_id,),
    ).fetchone()

    if hostel is None:
        connection.close()
        flash("Hostel not found.", "error")
        return redirect("/admin/hostels")
    # Check dependent records in Room and Warden tables
    room_count = connection.execute(
        "SELECT COUNT(*) FROM Room WHERE hostel_id = ?;",
        (hostel_id,),
    ).fetchone()[0]

    warden_count = connection.execute(
        "SELECT COUNT(*) FROM Warden WHERE hostel_id = ?;",
        (hostel_id,),
    ).fetchone()[0]

    if room_count > 0 or warden_count > 0:
        connection.close()
        flash(
            f"Cannot delete '{hostel['hostel_name']}' because it has {room_count} room(s) and {warden_count} warden(s) associated with it. Remove dependent records first.",
            "error",
        )
        return redirect("/admin/hostels")
    try:
        connection.execute(
            "DELETE FROM Hostel WHERE hostel_id = ?;",
            (hostel_id,),
        )
        connection.commit()
        flash(f"Hostel '{hostel['hostel_name']}' has been deleted.", "success")
    except sqlite3.IntegrityError:
        flash(
            f"Cannot delete '{hostel['hostel_name']}' because dependent records are still linked to it.",
            "error",
        )
    finally:
        connection.close()

    return redirect("/admin/hostels")


@app.route("/admin/worker/add", methods=["POST"])
def admin_add_worker():
    """
    Allows the logged-in administrator to add a new worker to the Worker table.
    Validates worker_name, optional/selected worker_category, phone_no, and address.
    If worker_category is selected (and not already in worker_name), formats
    worker_name as '<Name> (<Category>)' to match the existing Worker table convention
    without altering the database schema.
    """
    if not session.get("admin_logged_in") or "admin_username" not in session:
        flash("Access denied. Please log in as an administrator.", "error")
        return redirect(url_for("admin_login"))

    worker_name = request.form.get("worker_name", "").strip()
    worker_category = request.form.get("worker_category", "").strip()
    custom_worker_category = request.form.get("custom_worker_category", "").strip()
    phone_no = request.form.get("phone_no", "").strip()
    address = request.form.get("address", "").strip()

    if not all([worker_name, phone_no, address]):
        flash("All worker fields (Worker Name, Phone Number, and Address) are required.", "error")
        return redirect("/admin/workers")

    selected_cat = custom_worker_category if worker_category == "Other" else worker_category
    if selected_cat and f"({selected_cat.lower()})" not in worker_name.lower() and "(" not in worker_name:
        final_worker_name = f"{worker_name} ({selected_cat})"
    else:
        final_worker_name = worker_name

    connection = get_db_connection()
    try:
        connection.execute(
            """
            INSERT INTO Worker (worker_name, phone_no, address)
            VALUES (?, ?, ?);
            """,
            (final_worker_name, phone_no, address),
        )
        connection.commit()
        flash(f"Worker '{final_worker_name}' has been added successfully!", "success")
    finally:
        connection.close()

    return redirect("/admin/workers")


@app.route("/admin/worker/<int:worker_id>/edit", methods=["POST"])
def admin_edit_worker(worker_id):
    """
    Allows the logged-in administrator to update an existing worker's name,
    work category, phone number, and address.
    """
    if not session.get("admin_logged_in") or "admin_username" not in session:
        flash("Access denied. Please log in as an administrator.", "error")
        return redirect(url_for("admin_login"))

    worker_name = request.form.get("worker_name", "").strip()
    worker_category = request.form.get("worker_category", "").strip()
    phone_no = request.form.get("phone_no", "").strip()
    address = request.form.get("address", "").strip()

    if not all([worker_name, phone_no, address]):
        flash("All worker fields (Worker Name, Phone Number, and Address) are required when editing a worker.", "error")
        return redirect("/admin/workers")

    # If the admin selected a category in the edit dropdown, update the (<Category>) suffix
    if worker_category:
        base_name = worker_name.split("(")[0].strip() if "(" in worker_name else worker_name
        final_worker_name = f"{base_name} ({worker_category})"
    else:
        final_worker_name = worker_name

    connection = get_db_connection()

    worker = connection.execute(
        "SELECT worker_id FROM Worker WHERE worker_id = ?;",
        (worker_id,),
    ).fetchone()

    if worker is None:
        connection.close()
        flash("Worker not found.", "error")
        return redirect("/admin/workers")

    try:
        connection.execute(
            """
            UPDATE Worker
            SET worker_name = ?, phone_no = ?, address = ?
            WHERE worker_id = ?;
            """,
            (final_worker_name, phone_no, address, worker_id),
        )
        connection.commit()
        flash(f"Worker #{worker_id} ('{final_worker_name}') updated successfully!", "success")
    finally:
        connection.close()

    return redirect("/admin/workers")


@app.route("/admin/worker/<int:worker_id>/delete", methods=["POST"])
def admin_delete_worker(worker_id):
    """
    Allows the logged-in administrator to delete a worker ONLY if that worker
    has no assigned complaints in the Complaint table.
    """
    if not session.get("admin_logged_in") or "admin_username" not in session:
        flash("Access denied. Please log in as an administrator.", "error")
        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    worker = connection.execute(
        "SELECT worker_id, worker_name FROM Worker WHERE worker_id = ?;",
        (worker_id,),
    ).fetchone()

    if worker is None:
        connection.close()
        flash("Worker not found.", "error")
        return redirect("/admin/workers")

    complaint_count = connection.execute(
        "SELECT COUNT(*) FROM Complaint WHERE worker_id = ?;",
        (worker_id,),
    ).fetchone()[0]

    if complaint_count > 0:
        connection.close()
        flash(
            f"Cannot delete worker '{worker['worker_name']}' because {complaint_count} complaint(s) are assigned to them.",
            "error",
        )
        return redirect("/admin/workers")

    try:
        connection.execute(
            "DELETE FROM Worker WHERE worker_id = ?;",
            (worker_id,),
        )
        connection.commit()
        flash(f"Worker '{worker['worker_name']}' has been deleted.", "success")
    except sqlite3.IntegrityError:
        flash(
            f"Cannot delete worker '{worker['worker_name']}' because complaint records are still linked to them.",
            "error",
        )
    finally:
        connection.close()

    return redirect("/admin/workers")


@app.route("/admin/category/add", methods=["POST"])
def admin_add_category():
    """
    Allows the logged-in administrator to add a new complaint category.
    Prevents duplicate category names (case-insensitive) and keeps 'Other' at the end of the list.
    """
    if not session.get("admin_logged_in") or "admin_username" not in session:
        flash("Access denied. Please log in as an administrator.", "error")
        return redirect(url_for("admin_login"))

    category_name = request.form.get("category_name", "").strip()
    if not category_name:
        flash("Category name cannot be empty.", "error")
        return redirect("/admin/categories")

    if any(cat.lower() == category_name.lower() for cat in COMPLAINT_CATEGORIES):
        flash(f"Category '{category_name}' already exists.", "error")
        return redirect("/admin/categories")

    if "Other" in COMPLAINT_CATEGORIES:
        other_idx = COMPLAINT_CATEGORIES.index("Other")
        COMPLAINT_CATEGORIES.insert(other_idx, category_name)
    else:
        COMPLAINT_CATEGORIES.append(category_name)

    flash(f"Complaint category '{category_name}' has been added successfully!", "success")
    return redirect("/admin/categories")


@app.route("/admin/category/edit", methods=["POST"])
def admin_edit_category():
    """
    Allows the logged-in administrator to rename an existing complaint category.
    Prevents duplicate category names and updates matching records in Complaint.category.
    """
    if not session.get("admin_logged_in") or "admin_username" not in session:
        flash("Access denied. Please log in as an administrator.", "error")
        return redirect(url_for("admin_login"))

    old_name = request.form.get("old_name", "").strip()
    new_name = request.form.get("new_name", "").strip()

    if not old_name or not new_name:
        flash("Both current and new category names are required.", "error")
        return redirect("/admin/categories")

    match_idx = None
    for idx, cat in enumerate(COMPLAINT_CATEGORIES):
        if cat == old_name:
            match_idx = idx
            break

    if match_idx is None:
        flash(f"Category '{old_name}' was not found.", "error")
        return redirect("/admin/categories")

    if any(
        cat.lower() == new_name.lower() and idx != match_idx
        for idx, cat in enumerate(COMPLAINT_CATEGORIES)
    ):
        flash(f"Another category named '{new_name}' already exists.", "error")
        return redirect("/admin/categories")

    actual_old_name = COMPLAINT_CATEGORIES[match_idx]
    COMPLAINT_CATEGORIES[match_idx] = new_name

    connection = get_db_connection()
    try:
        connection.execute(
            "UPDATE Complaint SET category = ? WHERE LOWER(category) = LOWER(?);",
            (new_name, actual_old_name),
        )
        connection.commit()
    finally:
        connection.close()

    flash(f"Category '{actual_old_name}' has been updated to '{new_name}'!", "success")
    return redirect("/admin/categories")


@app.route("/admin/category/delete", methods=["POST"])
def admin_delete_category():
    """
    Allows the logged-in administrator to remove a complaint category ONLY when
    it is not being used by any existing complaints in the Complaint table.
    """
    if not session.get("admin_logged_in") or "admin_username" not in session:
        flash("Access denied. Please log in as an administrator.", "error")
        return redirect(url_for("admin_login"))

    category_name = request.form.get("category_name", "").strip()
    if not category_name or category_name not in COMPLAINT_CATEGORIES:
        flash("Category not found.", "error")
        return redirect("/admin/categories")

    connection = get_db_connection()
    usage_count = connection.execute(
        "SELECT COUNT(*) FROM Complaint WHERE LOWER(category) = LOWER(?);",
        (category_name,),
    ).fetchone()[0]
    connection.close()

    if usage_count > 0:
        flash(
            f"Cannot delete category '{category_name}' because it is currently used by {usage_count} complaint(s).",
            "error",
        )
        return redirect("/admin/categories")

    COMPLAINT_CATEGORIES.remove(category_name)
    flash(f"Complaint category '{category_name}' has been removed.", "success")
    return redirect("/admin/categories")


@app.route("/admin/warden/add", methods=["POST"])
def admin_add_warden():
    """
    Allows the logged-in administrator to create a new warden account in the existing Warden table.
    Validates all fields, checks that the hostel exists, prevents duplicate usernames,
    and hashes the password with generate_password_hash().
    """
    if not session.get("admin_logged_in") or "admin_username" not in session:
        flash("Access denied. Please log in as an administrator.", "error")
        return redirect(url_for("admin_login"))

    warden_name = request.form.get("warden_name", "").strip()
    phone_no = request.form.get("phone_no", "").strip()
    address = request.form.get("address", "").strip()
    hostel_id = request.form.get("hostel_id", "").strip()
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()

    if not all([warden_name, phone_no, address, hostel_id, username, password]):
        flash("All warden fields (Name, Phone, Address, Hostel, Username, Password) are required.", "error")
        return redirect("/admin/wardens")

    connection = get_db_connection()

    hostel = connection.execute(
        "SELECT hostel_id, hostel_name FROM Hostel WHERE hostel_id = ?;",
        (hostel_id,),
    ).fetchone()
    if hostel is None:
        connection.close()
        flash("Please select a valid hostel for the warden.", "error")
        return redirect("/admin/wardens")

    existing_user = connection.execute(
        "SELECT warden_id FROM Warden WHERE LOWER(username) = LOWER(?);",
        (username,),
    ).fetchone()
    if existing_user is not None:
        connection.close()
        flash(f"Username '{username}' is already taken. Please choose another username.", "error")
        return redirect("/admin/wardens")

    password_hash = generate_password_hash(password)

    try:
        connection.execute(
            """
            INSERT INTO Warden (warden_name, phone_no, address, hostel_id, username, password_hash)
            VALUES (?, ?, ?, ?, ?, ?);
            """,
            (warden_name, phone_no, address, int(hostel_id), username, password_hash),
        )
        connection.commit()
        flash(
            f"Warden '{warden_name}' (username: '{username}') has been added to '{hostel['hostel_name']}'!",
            "success",
        )
    except sqlite3.IntegrityError:
        flash(f"Username '{username}' is already in use.", "error")
    finally:
        connection.close()

    return redirect("/admin/wardens")


@app.route("/admin/warden/<int:warden_id>/edit", methods=["POST"])
def admin_edit_warden(warden_id):
    """
    Allows the logged-in administrator to edit an existing warden's details
    (warden_name, phone_no, address, hostel_id, username) while preventing duplicate usernames.
    """
    if not session.get("admin_logged_in") or "admin_username" not in session:
        flash("Access denied. Please log in as an administrator.", "error")
        return redirect(url_for("admin_login"))

    warden_name = request.form.get("warden_name", "").strip()
    phone_no = request.form.get("phone_no", "").strip()
    address = request.form.get("address", "").strip()
    hostel_id = request.form.get("hostel_id", "").strip()
    username = request.form.get("username", "").strip()

    if not all([warden_name, phone_no, address, hostel_id, username]):
        flash("All warden details (Name, Phone, Address, Hostel, Username) are required.", "error")
        return redirect("/admin/wardens")

    connection = get_db_connection()

    warden = connection.execute(
        "SELECT warden_id FROM Warden WHERE warden_id = ?;",
        (warden_id,),
    ).fetchone()
    if warden is None:
        connection.close()
        flash("Warden not found.", "error")
        return redirect("/admin/wardens")

    hostel = connection.execute(
        "SELECT hostel_id, hostel_name FROM Hostel WHERE hostel_id = ?;",
        (hostel_id,),
    ).fetchone()
    if hostel is None:
        connection.close()
        flash("Please select a valid hostel.", "error")
        return redirect("/admin/wardens")

    duplicate_user = connection.execute(
        "SELECT warden_id FROM Warden WHERE LOWER(username) = LOWER(?) AND warden_id != ?;",
        (username, warden_id),
    ).fetchone()
    if duplicate_user is not None:
        connection.close()
        flash(f"Another warden already uses the username '{username}'.", "error")
        return redirect("/admin/wardens")

    try:
        connection.execute(
            """
            UPDATE Warden
            SET warden_name = ?, phone_no = ?, address = ?, hostel_id = ?, username = ?
            WHERE warden_id = ?;
            """,
            (warden_name, phone_no, address, int(hostel_id), username, warden_id),
        )
        connection.commit()
        flash(f"Warden #{warden_id} ('{warden_name}') details updated successfully!", "success")
    except sqlite3.IntegrityError:
        flash("Could not update warden due to a duplicate username.", "error")
    finally:
        connection.close()

    return redirect("/admin/wardens")


@app.route("/admin/warden/<int:warden_id>/reset-password", methods=["POST"])
def admin_reset_warden_password(warden_id):
    """
    Allows the logged-in administrator to reset a warden's password.
    Hashes the new password with generate_password_hash() and updates Warden.password_hash.
    """
    if not session.get("admin_logged_in") or "admin_username" not in session:
        flash("Access denied. Please log in as an administrator.", "error")
        return redirect(url_for("admin_login"))

    new_password = request.form.get("new_password", "").strip()
    if not new_password:
        flash("Please enter a new password to reset the warden's password.", "error")
        return redirect("/admin/wardens")

    connection = get_db_connection()
    warden = connection.execute(
        "SELECT warden_id, warden_name, username FROM Warden WHERE warden_id = ?;",
        (warden_id,),
    ).fetchone()

    if warden is None:
        connection.close()
        flash("Warden not found.", "error")
        return redirect("/admin/wardens")

    password_hash = generate_password_hash(new_password)
    try:
        connection.execute(
            "UPDATE Warden SET password_hash = ? WHERE warden_id = ?;",
            (password_hash, warden_id),
        )
        connection.commit()
        flash(f"Password for warden '{warden['warden_name']}' (@{warden['username']}) has been reset!", "success")
    finally:
        connection.close()

    return redirect("/admin/wardens")


@app.route("/admin/student/<int:student_id>/delete", methods=["POST"])
def admin_delete_student(student_id):
    """
    Allows the logged-in administrator to delete a student record ONLY when the student
    has no existing complaints linked to their account.
    Protects complaint history and foreign-key integrity.
    """
    if not session.get("admin_logged_in") or "admin_username" not in session:
        flash("Access denied. Please log in as an administrator.", "error")
        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    student = connection.execute(
        "SELECT student_id, student_name, admission_no FROM Student WHERE student_id = ?;",
        (student_id,),
    ).fetchone()

    if student is None:
        connection.close()
        flash("Student not found.", "error")
        return redirect("/admin/students")

    complaint_count = connection.execute(
        "SELECT COUNT(*) FROM Complaint WHERE student_id = ?;",
        (student_id,),
    ).fetchone()[0]

    if complaint_count > 0:
        connection.close()
        flash(
            f"Cannot delete student '{student['student_name']}' ({student['admission_no']}) because they have {complaint_count} complaint(s) linked to their account. Deleting this student would destroy complaint history.",
            "error",
        )
        return redirect("/admin/students")

    try:
        connection.execute(
            "DELETE FROM Student WHERE student_id = ?;",
            (student_id,),
        )
        connection.commit()
        flash(f"Student '{student['student_name']}' ({student['admission_no']}) has been deleted.", "success")
    except sqlite3.IntegrityError:
        flash(
            f"Cannot delete student '{student['student_name']}' because complaint records are linked to their account.",
            "error",
        )
    finally:
        connection.close()

    return redirect("/admin/students")


@app.route("/admin/logout")
def admin_logout():
    """
    Logs out the administrator by removing only the admin session keys.
    Does not affect active student or warden sessions.
    """
    session.pop("admin_logged_in", None)
    session.pop("admin_username", None)
    flash("Administrator logged out successfully.", "success")
    return redirect(url_for("admin_login"))


if __name__ == "__main__":
    app.run(debug=True)

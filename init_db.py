"""
HostelCare Database Initialization Script (init_db.py)
------------------------------------------------------
This script creates the SQLite database file (hostelcare.db),
runs schema.sql to create all 6 tables, and inserts initial sample
records for Hostels, Rooms, Workers, and Warden accounts.
"""

import os
import sqlite3
import tempfile
from werkzeug.security import generate_password_hash


def get_database_path():
    """
    Returns the database path:
    - Uses /tmp in serverless environments (Vercel / AWS Lambda) where project folder is read-only.
    - Uses local project directory for local development and persistent servers.
    """
    if os.environ.get("VERCEL") or os.environ.get("AWS_LAMBDA_FUNCTION_NAME"):
        return os.path.join(tempfile.gettempdir(), "hostelcare.db")
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "hostelcare.db")


DATABASE_NAME = get_database_path()
SCHEMA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")


# Fast, highly optimized password hashes for default demonstration accounts (~15ms verification)
STUDENT_PASSWORD_HASH = generate_password_hash("student123", method="pbkdf2:sha256:50000")
WARDEN1_PASSWORD_HASH = generate_password_hash("warden123", method="pbkdf2:sha256:50000")
WARDEN2_PASSWORD_HASH = generate_password_hash("warden456", method="pbkdf2:sha256:50000")


def seed_sample_students(connection):
    """
    Safely inserts 4 realistic sample student records if they do not already exist.
    Uses INSERT OR IGNORE based on UNIQUE (admission_no) and UNIQUE (username).
    Never overwrites or duplicates existing records.
    """
    cursor = connection.cursor()

    # Look up room_id for room '101' & '102' under Hostel 1 (Boys) and Hostel 2 (Girls)
    r_b101 = cursor.execute("SELECT room_id FROM Room WHERE hostel_id = 1 AND room_no = '101';").fetchone()
    r_b102 = cursor.execute("SELECT room_id FROM Room WHERE hostel_id = 1 AND room_no = '102';").fetchone()
    r_g101 = cursor.execute("SELECT room_id FROM Room WHERE hostel_id = 2 AND room_no = '101';").fetchone()
    r_g102 = cursor.execute("SELECT room_id FROM Room WHERE hostel_id = 2 AND room_no = '102';").fetchone()

    room_b101_id = r_b101[0] if r_b101 else 1
    room_b102_id = r_b102[0] if r_b102 else 2
    room_g101_id = r_g101[0] if r_g101 else 4
    room_g102_id = r_g102[0] if r_g102 else 5

    sample_students = [
        ("Rahul Menon", "23IT101", "9447100001", "Male", 3, room_b101_id, "rahul", STUDENT_PASSWORD_HASH),
        ("Arjun K.", "23IT102", "9447100002", "Male", 3, room_b102_id, "arjun", STUDENT_PASSWORD_HASH),
        ("Nivedya Ganesan", "23IT103", "9447100003", "Female", 3, room_g101_id, "nivedya", STUDENT_PASSWORD_HASH),
        ("Anjana P.K.", "23IT104", "9447100004", "Female", 3, room_g102_id, "anjana", STUDENT_PASSWORD_HASH),
    ]

    for stu in sample_students:
        cursor.execute(
            """
            INSERT OR IGNORE INTO Student (
                student_name, admission_no, phone_no, sex, semester, room_id, username, password_hash
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """,
            stu,
        )


def seed_sample_complaints(connection):
    """
    Safely inserts initial sample complaints if the Complaint table is currently empty.
    Provides realistic demonstration data for Student and Warden portals.
    """
    cursor = connection.cursor()
    count = cursor.execute("SELECT COUNT(*) FROM Complaint;").fetchone()[0]
    if count == 0:
        # Check student IDs for rahul and nivedya
        rahul = cursor.execute("SELECT student_id FROM Student WHERE username = 'rahul';").fetchone()
        nivedya = cursor.execute("SELECT student_id FROM Student WHERE username = 'nivedya';").fetchone()
        worker1 = cursor.execute("SELECT worker_id FROM Worker ORDER BY worker_id LIMIT 1;").fetchone()

        if rahul and nivedya:
            sample_complaints = [
                (
                    rahul[0],
                    "Electrical",
                    "Ceiling fan speed regulator in Room 101 is not working properly.",
                    "2026-11-01",
                    "In Progress",
                    worker1[0] if worker1 else 1,
                    "2026-11-02",
                    None,
                    "Electrician inspected the regulator; replacement switch requested.",
                    None,
                ),
                (
                    nivedya[0],
                    "Plumbing",
                    "Washroom water tap in Room 101 is leaking continuously.",
                    "2026-11-02",
                    "Pending",
                    None,
                    None,
                    None,
                    None,
                    None,
                ),
            ]
            cursor.executemany(
                """
                INSERT INTO Complaint (
                    student_id, category, description, submitted_date, status,
                    worker_id, visit_date, work_completed_date, resolution_details, student_feedback
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                sample_complaints,
            )


def create_database():
    """Connects to SQLite, executes schema.sql, and seeds initial data."""
    # Connect to the SQLite database (creates hostelcare.db if it does not exist)
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    # Enable Foreign Key enforcement in SQLite
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Read and execute the SQL schema file to create the 6 tables
    with open(SCHEMA_FILE, "r", encoding="utf-8") as file:
        schema_sql = file.read()
    cursor.executescript(schema_sql)
    print("Step 1: All 6 tables created successfully from schema.sql.")

    # 2. Insert sample Hostels
    hostels = [
        ("Sunrise Boys Hostel", "North Campus", "Block A, College Road", "Boys"),
        ("Lotus Girls Hostel", "South Campus", "Block B, Garden Avenue", "Girls"),
    ]
    cursor.executemany(
        """
        INSERT INTO Hostel (hostel_name, location, address, hostel_type)
        VALUES (?, ?, ?, ?);
        """,
        hostels,
    )
    print("Step 2: Sample hostels inserted.")

    # 3. Insert sample Rooms
    rooms = [
        ("101", "Double Sharing", 1),
        ("102", "Triple Sharing", 1),
        ("103", "Single", 1),
        ("101", "Double Sharing", 2),
        ("102", "Triple Sharing", 2),
        ("103", "Single", 2),
    ]
    cursor.executemany(
        """
        INSERT INTO Room (room_no, room_type, hostel_id)
        VALUES (?, ?, ?);
        """,
        rooms,
    )
    print("Step 3: Sample rooms inserted for both hostels.")

    # 4. Insert sample Wardens with securely hashed passwords
    wardens = [
        (
            "Prof. Rajesh Sharma",
            "9876543210",
            "Staff Quarters Q-12, North Campus",
            1,  # Assigned to Sunrise Boys Hostel (hostel_id = 1)
            "warden_boys",
            WARDEN1_PASSWORD_HASH,
        ),
        (
            "Prof. Anita Nair",
            "9876543211",
            "Staff Quarters Q-15, South Campus",
            2,  # Assigned to Lotus Girls Hostel (hostel_id = 2)
            "warden_girls",
            WARDEN2_PASSWORD_HASH,
        ),
    ]
    cursor.executemany(
        """
        INSERT INTO Warden (warden_name, phone_no, address, hostel_id, username, password_hash)
        VALUES (?, ?, ?, ?, ?, ?);
        """,
        wardens,
    )
    print("Step 4: Sample warden accounts created with hashed passwords.")

    # 5. Insert sample Maintenance Workers
    workers = [
        ("Ramesh Kumar (Electrician)", "9123456780", "Sector 4, City Market"),
        ("Suresh Babu (Plumber)", "9123456781", "Near Railway Station"),
        ("Mahesh Verma (Carpenter)", "9123456782", "Old Town Road"),
        ("Dinesh Das (Internet & IT)", "9123456783", "Campus Tech Park"),
    ]
    cursor.executemany(
        """
        INSERT INTO Worker (worker_name, phone_no, address)
        VALUES (?, ?, ?);
        """,
        workers,
    )
    print("Step 5: Sample maintenance workers inserted.")

    # 6. Insert sample Students
    seed_sample_students(connection)
    print("Step 6: Sample student accounts inserted.")

    # 7. Insert sample Complaints
    seed_sample_complaints(connection)
    print("Step 7: Sample initial complaints inserted.")

    # Save (commit) all changes and close the connection
    connection.commit()
    connection.close()
    print(f"Database '{DATABASE_NAME}' initialized and ready!")


def verify_database():
    """Reads back the tables and sample rows to verify everything works."""
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    print("\n--- DATABASE VERIFICATION REPORT ---")

    # List all created tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    tables = [row[0] for row in cursor.fetchall()]
    print("Tables created:", ", ".join(tables))

    # Show Hostels
    print("\n[Hostel Table]")
    for row in cursor.execute("SELECT * FROM Hostel;"):
        print(" ", row)

    # Show Rooms joined with Hostel Name
    print("\n[Room Table (with Hostel Name)]")
    for row in cursor.execute(
        """
        SELECT Room.room_id, Room.room_no, Room.room_type, Hostel.hostel_name
        FROM Room
        JOIN Hostel ON Room.hostel_id = Hostel.hostel_id;
        """
    ):
        print(" ", row)

    # Show Wardens (printing only a preview of password_hash to verify it is hashed)
    print("\n[Warden Table]")
    for row in cursor.execute(
        "SELECT warden_id, warden_name, username, hostel_id, substr(password_hash, 1, 25) || '...' FROM Warden;"
    ):
        print(" ", row)

    # Show Workers
    print("\n[Worker Table]")
    for row in cursor.execute("SELECT * FROM Worker;"):
        print(" ", row)

    # Show Students
    print("\n[Student Table]")
    for row in cursor.execute(
        "SELECT student_id, student_name, admission_no, username, room_id, substr(password_hash, 1, 25) || '...' FROM Student;"
    ):
        print(" ", row)

    # Show Complaints
    print("\n[Complaint Table]")
    for row in cursor.execute("SELECT complaint_id, student_id, category, status, description FROM Complaint;"):
        print(" ", row)

    # Test constraints (Composite UNIQUE and Foreign Key)
    print("\n[Testing Database Constraints]")
    try:
        # Try inserting duplicate room_no '101' in Hostel 1 (should fail)
        cursor.execute("INSERT INTO Room (room_no, room_type, hostel_id) VALUES ('101', 'Single', 1);")
    except sqlite3.IntegrityError as error:
        print("  PASS: Duplicate room in same hostel blocked ->", error)

    try:
        # Try inserting a room for a non-existent hostel_id 999 (should fail)
        cursor.execute("INSERT INTO Room (room_no, room_type, hostel_id) VALUES ('999', 'Single', 999);")
    except sqlite3.IntegrityError as error:
        print("  PASS: Invalid foreign key blocked ->", error)

    connection.close()


if __name__ == "__main__":
    create_database()
    verify_database()

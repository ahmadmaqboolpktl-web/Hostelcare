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
    # Notice that both Hostel 1 and Hostel 2 have room_no '101' and '102'.
    # Our composite UNIQUE (hostel_id, room_no) constraint allows this!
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
    # generate_password_hash() converts the plain-text password into a secure one-way hash
    warden1_password_hash = generate_password_hash("warden123")
    warden2_password_hash = generate_password_hash("warden456")

    wardens = [
        (
            "Prof. Rajesh Sharma",
            "9876543210",
            "Staff Quarters Q-12, North Campus",
            1,  # Assigned to Sunrise Boys Hostel (hostel_id = 1)
            "warden_boys",
            warden1_password_hash,
        ),
        (
            "Prof. Anita Nair",
            "9876543211",
            "Staff Quarters Q-15, South Campus",
            2,  # Assigned to Lotus Girls Hostel (hostel_id = 2)
            "warden_girls",
            warden2_password_hash,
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

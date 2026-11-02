-- HostelCare: Hostel Complaint Management System
-- Database Schema (SQLite)

-- Enable foreign key constraints in SQLite
PRAGMA foreign_keys = ON;

-- Drop existing tables in reverse dependency order to allow clean resets
DROP TABLE IF EXISTS Complaint;
DROP TABLE IF EXISTS Student;
DROP TABLE IF EXISTS Warden;
DROP TABLE IF EXISTS Worker;
DROP TABLE IF EXISTS Room;
DROP TABLE IF EXISTS Hostel;

-- 1. Hostel Table
CREATE TABLE Hostel (
    hostel_id INTEGER PRIMARY KEY AUTOINCREMENT,
    hostel_name TEXT NOT NULL UNIQUE,
    location TEXT NOT NULL,
    address TEXT NOT NULL,
    hostel_type TEXT NOT NULL
);

-- 2. Room Table
-- Each room belongs to one hostel.
-- UNIQUE (hostel_id, room_no) ensures room numbers are unique inside a hostel,
-- while allowing the same room number (e.g., "101") in different hostels.
CREATE TABLE Room (
    room_id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_no TEXT NOT NULL,
    room_type TEXT NOT NULL,
    hostel_id INTEGER NOT NULL,
    UNIQUE (hostel_id, room_no),
    FOREIGN KEY (hostel_id) REFERENCES Hostel (hostel_id)
);

-- 3. Student Table
-- Each student stays in one room. One room can have multiple students.
-- admission_no and username must be unique across all students.
CREATE TABLE Student (
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT NOT NULL,
    admission_no TEXT NOT NULL UNIQUE,
    phone_no TEXT NOT NULL,
    sex TEXT NOT NULL,
    semester INTEGER NOT NULL,
    room_id INTEGER NOT NULL,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    FOREIGN KEY (room_id) REFERENCES Room (room_id)
);

-- 4. Warden Table
-- Each warden manages a hostel. username is unique across wardens.
CREATE TABLE Warden (
    warden_id INTEGER PRIMARY KEY AUTOINCREMENT,
    warden_name TEXT NOT NULL,
    phone_no TEXT NOT NULL,
    address TEXT NOT NULL,
    hostel_id INTEGER NOT NULL,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    FOREIGN KEY (hostel_id) REFERENCES Hostel (hostel_id)
);

-- 5. Worker Table
-- Stores maintenance workers (electricians, plumbers, carpenters, etc.).
CREATE TABLE Worker (
    worker_id INTEGER PRIMARY KEY AUTOINCREMENT,
    worker_name TEXT NOT NULL,
    phone_no TEXT NOT NULL,
    address TEXT NOT NULL
);

-- 6. Complaint Table
-- Connects a Student to their complaint, and optionally to an assigned Worker.
-- worker_id, visit_date, work_completed_date, resolution_details, and student_feedback
-- are NULL when a complaint is first submitted.
CREATE TABLE Complaint (
    complaint_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Submitted',
    worker_id INTEGER DEFAULT NULL,
    submitted_date TEXT NOT NULL,
    visit_date TEXT DEFAULT NULL,
    work_completed_date TEXT DEFAULT NULL,
    resolution_details TEXT DEFAULT NULL,
    student_feedback TEXT DEFAULT NULL,
    FOREIGN KEY (student_id) REFERENCES Student (student_id),
    FOREIGN KEY (worker_id) REFERENCES Worker (worker_id)
);

-- 7. High-Performance B-Tree Indexes for Foreign Keys & Status Filters
CREATE INDEX IF NOT EXISTS idx_complaint_student ON Complaint (student_id);
CREATE INDEX IF NOT EXISTS idx_complaint_worker ON Complaint (worker_id);
CREATE INDEX IF NOT EXISTS idx_complaint_status ON Complaint (status);
CREATE INDEX IF NOT EXISTS idx_room_hostel ON Room (hostel_id);
CREATE INDEX IF NOT EXISTS idx_student_room ON Student (room_id);
CREATE INDEX IF NOT EXISTS idx_warden_hostel ON Warden (hostel_id);

"""
HostelCare - DBMS Mini Project Presentation Generator
Creates a 24-slide widescreen PowerPoint presentation for:
LBS College of Engineering, Kasaragod - Dept of IT - S3 IT Group 5
"""

import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Color Palette Definitions (HostelCare Lavender/Purple Theme)
    C_DARK_BG = RGBColor(35, 26, 68)       # #231A44 - Deep royal purple for cover/closing
    C_PAGE_BG = RGBColor(248, 247, 253)    # #F8F7FD - Soft lavender tinted canvas
    C_CARD_BG = RGBColor(255, 255, 255)    # Pure white card background
    C_CARD_BORDER = RGBColor(225, 218, 248)# Soft purple card outline
    C_TEXT_DARK = RGBColor(45, 35, 78)     # Deep dark indigo text
    C_TEXT_MUTED = RGBColor(105, 96, 130)  # Muted slate purple
    C_PURPLE_PRIMARY = RGBColor(91, 62, 200)# Brand primary purple (#5B3EC8)
    C_PURPLE_LIGHT = RGBColor(124, 93, 240)# Bright purple accent
    C_PILL_BG = RGBColor(240, 236, 253)    # Pill/badge background
    C_CODE_BG = RGBColor(24, 21, 38)       # Dark code editor
    C_CODE_TEXT = RGBColor(234, 230, 250)  # Code text
    C_MINT = RGBColor(16, 185, 129)        # Green / Success
    C_AMBER = RGBColor(245, 158, 11)       # Amber / Warning
    C_ROSE = RGBColor(244, 63, 94)         # Rose / Danger
    C_CYAN = RGBColor(6, 182, 212)         # Cyan / Tech accent

    def set_slide_bg(slide, color):
        bg_shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        bg_shape.fill.solid()
        bg_shape.fill.fore_color.rgb = color
        bg_shape.line.color.rgb = color
        return bg_shape

    def add_header(slide, category, title, subtitle=None):
        # Pill badge
        pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.5), Inches(2.8), Inches(0.35))
        pill.fill.solid()
        pill.fill.fore_color.rgb = C_PILL_BG
        pill.line.color.rgb = C_PURPLE_LIGHT
        pill.line.width = Pt(1)
        tf_pill = pill.text_frame
        tf_pill.word_wrap = True
        p_pill = tf_pill.paragraphs[0]
        p_pill.text = category.upper()
        p_pill.font.size = Pt(9.5)
        p_pill.font.bold = True
        p_pill.font.color.rgb = C_PURPLE_PRIMARY
        p_pill.font.name = "Segoe UI"
        p_pill.alignment = PP_ALIGN.CENTER

        # Title
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.9), Inches(11.7), Inches(0.65))
        tf_title = title_box.text_frame
        tf_title.word_wrap = True
        tf_title.margin_left = tf_title.margin_top = tf_title.margin_right = tf_title.margin_bottom = 0
        p_t = tf_title.paragraphs[0]
        p_t.text = title
        p_t.font.size = Pt(22)
        p_t.font.bold = True
        p_t.font.color.rgb = C_TEXT_DARK
        p_t.font.name = "Segoe UI"

        if subtitle:
            p_sub = tf_title.add_paragraph()
            p_sub.text = subtitle
            p_sub.font.size = Pt(11)
            p_sub.font.color.rgb = C_TEXT_MUTED
            p_sub.font.name = "Segoe UI"

        # Subtle divider line
        divider = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.6), Inches(11.733), Inches(0.02))
        divider.fill.solid()
        divider.fill.fore_color.rgb = C_CARD_BORDER
        divider.line.fill.background()

    def add_card(slide, left, top, width, height, bg_color=C_CARD_BG, border_color=C_CARD_BORDER):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        card.line.color.rgb = border_color
        card.line.width = Pt(1.2)
        return card

    def add_notes(slide, notes_text):
        notes_slide = slide.notes_slide
        tf = notes_slide.notes_text_frame
        tf.text = notes_text.strip()

    print("Building Slide 1: Cover Slide...")
    # -------------------------------------------------------------
    # SLIDE 1: COVER SLIDE
    # -------------------------------------------------------------
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s1, C_DARK_BG)

    # Decorative header glowing banner
    banner = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.6), Inches(11.733), Inches(0.45))
    banner.fill.solid()
    banner.fill.fore_color.rgb = RGBColor(55, 42, 100)
    banner.line.color.rgb = RGBColor(124, 93, 240)
    tf_b = banner.text_frame
    p_b = tf_b.paragraphs[0]
    p_b.text = "LBS COLLEGE OF ENGINEERING, KASARAGOD  •  DEPARTMENT OF INFORMATION TECHNOLOGY"
    p_b.font.size = Pt(11)
    p_b.font.bold = True
    p_b.font.color.rgb = RGBColor(216, 204, 254)
    p_b.font.name = "Segoe UI"
    p_b.alignment = PP_ALIGN.CENTER

    # Project Title Box
    title_box = s1.shapes.add_textbox(Inches(0.8), Inches(1.3), Inches(11.733), Inches(2.2))
    tf_t = title_box.text_frame
    tf_t.word_wrap = True
    p1 = tf_t.paragraphs[0]
    p1.text = "HOSTEL COMPLAINT MANAGEMENT SYSTEM"
    p1.font.size = Pt(32)
    p1.font.bold = True
    p1.font.color.rgb = RGBColor(255, 255, 255)
    p1.font.name = "Segoe UI"

    p2 = tf_t.add_paragraph()
    p2.text = "HostelCare — A Relational Database Management System (DBMS) Mini Project"
    p2.font.size = Pt(16)
    p2.font.bold = True
    p2.font.color.rgb = RGBColor(196, 181, 253)
    p2.font.name = "Segoe UI"

    p3 = tf_t.add_paragraph()
    p3.text = "Academic Evaluation • Third Semester B.Tech IT (S3 IT) • Batch 2024–2028 • Group No: 5"
    p3.font.size = Pt(12)
    p3.font.color.rgb = RGBColor(220, 214, 247)
    p3.font.name = "Segoe UI"

    # Team Members Card
    team_card = add_card(s1, 0.8, 3.7, 5.7, 2.7, bg_color=RGBColor(45, 34, 82), border_color=RGBColor(124, 93, 240))
    tf_tc = team_card.text_frame
    tf_tc.word_wrap = True
    p_tc = tf_tc.paragraphs[0]
    p_tc.text = "PROJECT TEAM (GROUP 5)"
    p_tc.font.size = Pt(12)
    p_tc.font.bold = True
    p_tc.font.color.rgb = RGBColor(196, 181, 253)
    p_tc.font.name = "Segoe UI"

    members = [
        "1. Nivedya Ganesan",
        "2. Fathima Hiba",
        "3. Anakha N.C.",
        "4. Anjana P.K."
    ]
    for m in members:
        pm = tf_tc.add_paragraph()
        pm.text = m
        pm.font.size = Pt(13)
        pm.font.bold = True
        pm.font.color.rgb = RGBColor(255, 255, 255)
        pm.font.name = "Segoe UI"

    # Evaluation & Guide Details Card
    eval_card = add_card(s1, 6.8, 3.7, 5.7, 2.7, bg_color=RGBColor(45, 34, 82), border_color=RGBColor(124, 93, 240))
    tf_ec = eval_card.text_frame
    tf_ec.word_wrap = True
    p_ec = tf_ec.paragraphs[0]
    p_ec.text = "ACADEMIC DETAILS & EVALUATION"
    p_ec.font.size = Pt(12)
    p_ec.font.bold = True
    p_ec.font.color.rgb = RGBColor(196, 181, 253)
    p_ec.font.name = "Segoe UI"

    eval_items = [
        ("Project Guide:", "Professor Reema"),
        ("Institution:", "LBS College of Engineering, Kasaragod"),
        ("Live Deployment:", "https://hostelcare-73ot.onrender.com/"),
        ("GitHub Repository:", "https://github.com/ahmadmaqboolpktl-web/Hostelcare.git")
    ]
    for lbl, val in eval_items:
        pe = tf_ec.add_paragraph()
        pe.text = f"{lbl} {val}"
        pe.font.size = Pt(11)
        pe.font.color.rgb = RGBColor(240, 235, 255)
        pe.font.name = "Segoe UI"

    # Footer note
    footer = s1.shapes.add_textbox(Inches(0.8), Inches(6.7), Inches(11.733), Inches(0.4))
    tf_f = footer.text_frame
    p_f = tf_f.paragraphs[0]
    p_f.text = "HostelCare DBMS Project Presentation • Department of Information Technology • LBSCEK"
    p_f.font.size = Pt(10)
    p_f.font.color.rgb = RGBColor(165, 150, 210)
    p_f.alignment = PP_ALIGN.CENTER

    add_notes(s1, """
Good morning respected Professor Reema and dear classmates.
We are Group Number 5 from S3 Information Technology, LBS College of Engineering, Kasaragod.
Our project team consists of Nivedya Ganesan, Fathima Hiba, Anakha N.C., and Anjana P.K.
Today, we are proud to present our DBMS Mini Project: "HostelCare - Hostel Complaint Management System".
HostelCare is a fully functional web-based database management system designed to replace fragmented manual hostel complaint logs with an automated, transparent, and multi-user relational platform.
Our application is deployed live online on Render and backed by an SQLite relational database.
In this presentation, we will walk you through our database design, ER diagram, relational schemas, normalization up to BCNF, advanced SQL queries, ACID transaction management, and Python-Flask integration.
    """)

    print("Building Slide 2: Presentation Roadmap...")
    # -------------------------------------------------------------
    # SLIDE 2: PRESENTATION ROADMAP
    # -------------------------------------------------------------
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s2, C_PAGE_BG)
    add_header(s2, "Agenda & Structure", "Presentation Roadmap & Syllabus Coverage", "Comprehensive breakdown aligned with the KTU / DBMS Mini Project Curriculum")

    agenda_topics = [
        ("01", "Project Context & Motivation", "Problem statement, manual system pitfalls, and the proposed HostelCare relational architecture."),
        ("02", "Conceptual Design (ER Diagram)", "6 core entities, attribute classifications, primary/foreign keys, and exact cardinality ratios."),
        ("03", "Relational Schema & Constraints", "Relational mapping, foreign key enforcement, NOT NULL, domain validation, and composite uniqueness."),
        ("04", "Database Implementation (DDL)", "SQLite database creation, table DDLs, autoincrement keys, and schema generation scripts."),
        ("05", "Normalization Analysis", "Detailed 1NF, 2NF, 3NF, and BCNF justification demonstrating zero operational anomalies."),
        ("06", "SQL Operations & Advanced Queries", "CRUD implementation, multi-table INNER/LEFT JOINs, aggregations (COUNT, GROUP BY), and filters."),
        ("07", "Transaction Management & ACID", "Atomicity, consistency, isolation, and durability with real Python rollback/commit code."),
        ("08", "System Integration & Live Demo", "Flask backend architecture, UI portals (Student/Warden/Admin), test cases, and live cloud deployment.")
    ]

    card_w = 2.7
    card_h = 2.4
    for idx, (num, title, desc) in enumerate(agenda_topics):
        col = idx % 4
        row = idx // 4
        x = 0.8 + col * (card_w + 0.3)
        y = 1.9 + row * (card_h + 0.3)
        card = add_card(s2, x, y, card_w, card_h)
        tf = card.text_frame
        tf.word_wrap = True
        p_num = tf.paragraphs[0]
        p_num.text = num
        p_num.font.size = Pt(20)
        p_num.font.bold = True
        p_num.font.color.rgb = C_PURPLE_PRIMARY
        p_num.font.name = "Segoe UI"

        p_t = tf.add_paragraph()
        p_t.text = title
        p_t.font.size = Pt(11.5)
        p_t.font.bold = True
        p_t.font.color.rgb = C_TEXT_DARK
        p_t.font.name = "Segoe UI"

        p_d = tf.add_paragraph()
        p_d.text = desc
        p_d.font.size = Pt(9.5)
        p_d.font.color.rgb = C_TEXT_MUTED
        p_d.font.name = "Segoe UI"

    add_notes(s2, """
This slide outlines the agenda for our presentation.
Every single topic required by our DBMS syllabus has been systematically incorporated.
We will first establish the problem domain and conceptual data modeling with our Entity-Relationship diagram.
Then we move into relational schema mapping, SQLite database creation, and a rigorous normalization analysis proving 3NF/BCNF compliance.
Next, we examine the practical SQL queries powering our platform, followed by transaction handling and ACID properties.
Finally, we conclude with backend Flask integration, security, portal walkthroughs, and testing validation.
    """)

    print("Building Slide 3: Project Overview & Motivation...")
    # -------------------------------------------------------------
    # SLIDE 3: PROJECT OVERVIEW & MOTIVATION
    # -------------------------------------------------------------
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s3, C_PAGE_BG)
    add_header(s3, "Executive Summary", "Project Overview & Core Motivation", "Why institutional hostel complaint management demands a structured relational database")

    # Left main card
    card_left = add_card(s3, 0.8, 1.9, 6.5, 4.9)
    tf_l = card_left.text_frame
    tf_l.word_wrap = True
    p = tf_l.paragraphs[0]
    p.text = "THE HOSTEL COMPLAINT CHALLENGE"
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = C_PURPLE_PRIMARY

    challenges = [
        ("Institutional Scale:", "In colleges like LBSCEK, hundreds of students reside across multiple hostels (Boys & Girls). Managing plumbing, electrical, carpentry, and internet maintenance via physical paper registers leads to lost records, severe communication gaps, and zero accountability."),
        ("Delayed Resolutions:", "Students submit complaints on loose registers; wardens cannot systematically track pending vs resolved issues; workers visit without scheduled audit logs, resulting in repetitive follow-ups."),
        ("HostelCare Solution:", "A centralized 3-tier Relational Database Web Application where students lodge complaints online, wardens assign maintenance workers with scheduled visit dates, and administrators oversee multi-hostel operational statistics in real-time.")
    ]
    for title, desc in challenges:
        p_t = tf_l.add_paragraph()
        p_t.text = f"\n• {title}"
        p_t.font.size = Pt(11)
        p_t.font.bold = True
        p_t.font.color.rgb = C_TEXT_DARK
        p_d = tf_l.add_paragraph()
        p_d.text = desc
        p_d.font.size = Pt(10)
        p_d.font.color.rgb = C_TEXT_MUTED

    # Right side 3 feature cards
    r_cards = [
        ("Student Transparency", "Students track their complaint lifecycle through 5 distinct states: Submitted, Worker Assigned, In Progress, Work Completed, and Resolved with verified student feedback.", C_PURPLE_LIGHT),
        ("Warden Operational Control", "Hostel-specific wardens assign verified workers, schedule visit dates, log completion remarks, and resolve student disputes without cross-hostel data leakage.", C_PURPLE_PRIMARY),
        ("Admin Governance", "Centralized administration manages hostels, room capacities, worker profiles, and complaint categories with strict referential integrity protection.", C_DARK_BG)
    ]
    for idx, (title, desc, color) in enumerate(r_cards):
        y = 1.9 + idx * 1.65
        c = add_card(s3, 7.6, y, 4.9, 1.5)
        tf_rc = c.text_frame
        tf_rc.word_wrap = True
        p_rt = tf_rc.paragraphs[0]
        p_rt.text = title
        p_rt.font.size = Pt(12)
        p_rt.font.bold = True
        p_rt.font.color.rgb = color
        p_rd = tf_rc.add_paragraph()
        p_rd.text = desc
        p_rd.font.size = Pt(9.5)
        p_rd.font.color.rgb = C_TEXT_MUTED

    add_notes(s3, """
In any engineering college hostel, efficient maintenance is critical for student well-being.
Traditionally, students write complaints in a physical register at the security desk or warden office.
This manual process suffers from major flaws: pages get torn, complaints are missed, no timestamps exist, and there is zero proof of when a worker actually visited.
HostelCare bridges this gap by introducing a modern, centralized database application.
Students lodge their grievances digitally with designated categories and descriptions.
Wardens manage their respective hostels, assign verified workers, and track repairs.
Administrators have complete visibility across all hostels.
    """)

    print("Building Slide 4: Problem Statement: Existing vs Proposed...")
    # -------------------------------------------------------------
    # SLIDE 4: PROBLEM STATEMENT (EXISTING VS PROPOSED)
    # -------------------------------------------------------------
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s4, C_PAGE_BG)
    add_header(s4, "System Comparison", "Problem Statement: Manual vs. HostelCare DBMS", "Evaluating the operational and technological shift from paper registers to a relational DBMS")

    # Left: Existing Manual System
    card_manual = add_card(s4, 0.8, 1.9, 5.7, 4.9, bg_color=RGBColor(255, 250, 250), border_color=RGBColor(254, 202, 202))
    tf_m = card_manual.text_frame
    tf_m.word_wrap = True
    p_mt = tf_m.paragraphs[0]
    p_mt.text = "EXISTING MANUAL SYSTEM (PAPER-BASED)"
    p_mt.font.size = Pt(12)
    p_mt.font.bold = True
    p_mt.font.color.rgb = C_ROSE

    manual_points = [
        ("Data Redundancy & Inconsistency:", "Hostel details and student room allocations are manually duplicated across physical files, causing data divergence and human clerical errors."),
        ("Lack of Audit Trail:", "No timestamps or history exist. It is impossible to know when a complaint was logged, when the warden acted, or when the technician arrived."),
        ("No Concurrency or Remote Access:", "Only one person can access the physical register at a time. Students cannot check complaint status without walking to the office."),
        ("Zero Referential Integrity:", "Complaints are frequently registered for invalid rooms or without student verification, leading to unresolvable ghost tickets.")
    ]
    for lbl, txt in manual_points:
        p_l = tf_m.add_paragraph()
        p_l.text = f"\n✖ {lbl}"
        p_l.font.size = Pt(10.5)
        p_l.font.bold = True
        p_l.font.color.rgb = RGBColor(185, 28, 28)
        p_t = tf_m.add_paragraph()
        p_t.text = txt
        p_t.font.size = Pt(9.5)
        p_t.font.color.rgb = C_TEXT_MUTED

    # Right: Proposed HostelCare DBMS
    card_prop = add_card(s4, 6.8, 1.9, 5.7, 4.9, bg_color=RGBColor(250, 255, 252), border_color=RGBColor(167, 243, 208))
    tf_p = card_prop.text_frame
    tf_p.word_wrap = True
    p_pt = tf_p.paragraphs[0]
    p_pt.text = "PROPOSED HOSTELCARE DBMS (AUTOMATED)"
    p_pt.font.size = Pt(12)
    p_pt.font.bold = True
    p_pt.font.color.rgb = C_MINT

    prop_points = [
        ("Normalized Relational Schema:", "Normalized into 6 relational tables up to 3NF/BCNF. Eliminates update, insertion, and deletion anomalies completely."),
        ("Strict Integrity Constraints:", "Enforces Foreign Keys (`PRAGMA foreign_keys = ON`), Unique constraints on admissions and usernames, and composite room keys."),
        ("Automated Multi-User Concurrency:", "Instant multi-user access across Students, Wardens, and Admins with ACID transactions ensuring zero data corruption."),
        ("Complete Transparent Lifecycle:", "Every complaint progresses through verifiable timestamps: `submitted_date`, `visit_date`, `work_completed_date`, and closing feedback.")
    ]
    for lbl, txt in prop_points:
        p_l = tf_p.add_paragraph()
        p_l.text = f"\n✔ {lbl}"
        p_l.font.size = Pt(10.5)
        p_l.font.bold = True
        p_l.font.color.rgb = RGBColor(4, 120, 87)
        p_t = tf_p.add_paragraph()
        p_t.text = txt
        p_t.font.size = Pt(9.5)
        p_t.font.color.rgb = C_TEXT_MUTED

    add_notes(s4, """
This slide directly contrasts the existing traditional manual system against our proposed HostelCare DBMS.
In the existing system, manual paper logs suffer from data redundancy, missing audit trails, and zero integrity checks.
Students often complain about the same tap leak repeatedly because there is no feedback mechanism.
HostelCare replaces this with an automated, normalized relational database.
It guarantees entity integrity, referential integrity via foreign keys, and multi-user concurrency so students, wardens, and administrators can operate simultaneously in real-time.
    """)

    print("Building Slide 5: System Architecture...")
    # -------------------------------------------------------------
    # SLIDE 5: SYSTEM ARCHITECTURE
    # -------------------------------------------------------------
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s5, C_PAGE_BG)
    add_header(s5, "System Architecture", "Three-Tier Client-Server Architecture", "Modular separation of User Interface, Application Logic, and Database Storage")

    # 3 Architecture Tier Cards
    tiers = [
        ("TIER 1: PRESENTATION TIER", "Client-Side User Interface", [
            "Responsive Web Interface built with semantic HTML5 & custom CSS3.",
            "Lavender / Purple theme matching institutional aesthetics.",
            "Dynamic Jinja2 template rendering for Students, Wardens, and Admins.",
            "Client-side form validation, modal dialogues, and status badges."
        ], C_PURPLE_PRIMARY),
        ("TIER 2: APPLICATION TIER", "Flask Web Backend Engine (Python 3.13)", [
            "Modular Flask routing handling HTTP GET/POST endpoints.",
            "Werkzeug password hashing (`pbkdf2:sha256`) for enterprise security.",
            "Session-based Role-Based Access Control (RBAC) protecting endpoints.",
            "Transaction coordination, query building, and status state machine."
        ], C_PURPLE_LIGHT),
        ("TIER 3: DATABASE TIER", "Relational Engine (SQLite3 / hostelcare.db)", [
            "Normalized relational schema containing 6 interrelated tables.",
            "`PRAGMA foreign_keys = ON;` enforcing referential cascade safeguards.",
            "Connection factory (`sqlite3.Row`) enabling dictionary column access.",
            "Persistent ACID transactional logging with rollback protection."
        ], C_DARK_BG)
    ]

    for idx, (tier_title, sub, bullets, color) in enumerate(tiers):
        x = 0.8 + idx * 4.0
        c = add_card(s5, x, 1.9, 3.7, 4.9)
        tf = c.text_frame
        tf.word_wrap = True
        p_tt = tf.paragraphs[0]
        p_tt.text = tier_title
        p_tt.font.size = Pt(11.5)
        p_tt.font.bold = True
        p_tt.font.color.rgb = color

        p_sub = tf.add_paragraph()
        p_sub.text = sub
        p_sub.font.size = Pt(10)
        p_sub.font.bold = True
        p_sub.font.color.rgb = C_TEXT_DARK

        for b in bullets:
            pb = tf.add_paragraph()
            pb.text = f"\n▪ {b}"
            pb.font.size = Pt(9.5)
            pb.font.color.rgb = C_TEXT_MUTED

    add_notes(s5, """
Our application follows the standard 3-Tier Client-Server Architecture.
Tier 1 is the Presentation Layer, designed with HTML5, CSS3, and Jinja2 templates, offering responsive portals for students, wardens, and administrators.
Tier 2 is the Application Logic Layer implemented in Python using the Flask microframework. It manages routing, session authentication, password hashing, and business validation.
Tier 3 is the Database Layer implemented in SQLite. It stores relational data across 6 normalized tables with strict foreign key constraints and ACID transaction guarantees.
This separation of concerns makes our system robust, scalable, and easy to maintain.
    """)

    print("Building Slide 6: Entity-Relationship (ER) Diagram...")
    # -------------------------------------------------------------
    # SLIDE 6: ENTITY-RELATIONSHIP (ER) DIAGRAM
    # -------------------------------------------------------------
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s6, C_PAGE_BG)
    add_header(s6, "Conceptual Modeling", "Entity-Relationship (ER) Diagram", "Complete structural view of the 6 entities, attributes, primary keys, and relationships")

    # Table breakdown of the 6 entities
    er_entities = [
        ("HOSTEL", "Strong Entity", "PK: hostel_id", "Attributes: hostel_name (UNIQUE), location, address, hostel_type ('Boys' / 'Girls')"),
        ("ROOM", "Weak-Dependent", "PK: room_id", "FK: hostel_id → Hostel; Attributes: room_no, room_type; UNIQUE(hostel_id, room_no)"),
        ("STUDENT", "Strong Entity", "PK: student_id", "FK: room_id → Room; Attributes: student_name, admission_no (UQ), phone_no, sex, semester, username (UQ), password_hash"),
        ("WARDEN", "Strong Entity", "PK: warden_id", "FK: hostel_id → Hostel; Attributes: warden_name, phone_no, address, username (UQ), password_hash"),
        ("WORKER", "Strong Entity", "PK: worker_id", "Attributes: worker_name, phone_no, address (Electricians, Plumbers, Carpenters)"),
        ("COMPLAINT", "Transaction Entity", "PK: complaint_id", "FKs: student_id → Student, worker_id → Worker (NULLable); Attributes: category, description, status, dates, resolution, feedback")
    ]

    card_w = 3.7
    card_h = 2.3
    for idx, (ent, typ, keys, attrs) in enumerate(er_entities):
        col = idx % 3
        row = idx // 3
        x = 0.8 + col * (card_w + 0.3)
        y = 1.9 + row * (card_h + 0.3)
        c = add_card(s6, x, y, card_w, card_h)
        tf = c.text_frame
        tf.word_wrap = True
        p_e = tf.paragraphs[0]
        p_e.text = f"{ent}  [{typ}]"
        p_e.font.size = Pt(12)
        p_e.font.bold = True
        p_e.font.color.rgb = C_PURPLE_PRIMARY

        p_k = tf.add_paragraph()
        p_k.text = keys
        p_k.font.size = Pt(10)
        p_k.font.bold = True
        p_k.font.color.rgb = C_MINT

        p_a = tf.add_paragraph()
        p_a.text = attrs
        p_a.font.size = Pt(9)
        p_a.font.color.rgb = C_TEXT_MUTED

    add_notes(s6, """
Slide 6 represents the conceptual heart of our project: the Entity-Relationship (ER) Diagram.
We have identified 6 core entities in the HostelCare domain:
Hostel, Room, Student, Warden, Worker, and Complaint.
Notice the exact primary keys and foreign keys:
- Hostel has primary key hostel_id.
- Room has primary key room_id and foreign key hostel_id. Notice the composite uniqueness of hostel_id and room_no.
- Student has primary key student_id and foreign key room_id. Unique attributes are admission_no and username.
- Warden has primary key warden_id and foreign key hostel_id.
- Worker has primary key worker_id.
- Complaint is our central transaction entity linking student_id and an assigned worker_id.
    """)

    print("Building Slide 7: Relational Schema Mapping...")
    # -------------------------------------------------------------
    # SLIDE 7: RELATIONAL SCHEMA MAPPING
    # -------------------------------------------------------------
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s7, C_PAGE_BG)
    add_header(s7, "Logical Schema", "Relational Database Schema & Mapping", "Converting conceptual ER entities into normalized relational tables")

    # Schema Card
    c_schema = add_card(s7, 0.8, 1.9, 11.733, 4.9)
    tf_s = c_schema.text_frame
    tf_s.word_wrap = True
    p_st = tf_s.paragraphs[0]
    p_st.text = "FORMAL RELATIONAL NOTATION (Primary Keys Underlined, Foreign Keys Italicized)"
    p_st.font.size = Pt(11)
    p_st.font.bold = True
    p_st.font.color.rgb = C_PURPLE_PRIMARY

    relations = [
        ("1. HOSTEL", "Hostel ( hostel_id [PK], hostel_name [UQ], location, address, hostel_type )", "Stores independent hostel facilities (e.g. 'LH - Ladies Hostel', 'MH - Mens Hostel')."),
        ("2. ROOM", "Room ( room_id [PK], room_no, room_type, hostel_id [FK → Hostel.hostel_id] )", "Represents physical rooms. Composite candidate key: (hostel_id, room_no) prevents duplicate room numbers in the same hostel."),
        ("3. STUDENT", "Student ( student_id [PK], student_name, admission_no [UQ], phone_no, sex, semester, room_id [FK → Room.room_id], username [UQ], password_hash )", "Each registered student is allocated to exactly one room. Admission number and username are candidate keys."),
        ("4. WARDEN", "Warden ( warden_id [PK], warden_name, phone_no, address, hostel_id [FK → Hostel.hostel_id], username [UQ], password_hash )", "Administrative supervisor managing a specific hostel. Username is guaranteed unique."),
        ("5. WORKER", "Worker ( worker_id [PK], worker_name, phone_no, address )", "Maintenance personnel assigned to handle repairs (electrical, plumbing, carpentry)."),
        ("6. COMPLAINT", "Complaint ( complaint_id [PK], student_id [FK → Student], category, description, status, worker_id [FK → Worker], submitted_date, visit_date, work_completed_date, resolution_details, student_feedback )", "Core transactional table capturing the full grievance resolution lifecycle with foreign key bindings.")
    ]

    for title, formula, note in relations:
        pt = tf_s.add_paragraph()
        pt.text = f"\n{title}:  {formula}"
        pt.font.size = Pt(10)
        pt.font.bold = True
        pt.font.color.rgb = C_TEXT_DARK
        pn = tf_s.add_paragraph()
        pn.text = f"    ↳ {note}"
        pn.font.size = Pt(9)
        pn.font.color.rgb = C_TEXT_MUTED

    add_notes(s7, """
In this slide, we present the formal relational schema mapping derived from our ER model.
Each entity transforms cleanly into a relational table.
Notice how foreign keys are utilized to preserve referential associations:
- The Room relation includes hostel_id pointing to Hostel.
- The Student relation includes room_id pointing to Room.
- The Warden relation includes hostel_id pointing to Hostel.
- The Complaint relation incorporates student_id and worker_id.
All surrogate integer primary keys are autoincrementing integers, which guarantees high indexing performance in B-Tree index structures.
    """)

    print("Building Slide 8: Database Relationships & Cardinalities...")
    # -------------------------------------------------------------
    # SLIDE 8: DATABASE CARDINALITIES & RELATIONSHIPS
    # -------------------------------------------------------------
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s8, C_PAGE_BG)
    add_header(s8, "Relational Mechanics", "Entity Relationships & Cardinalities", "Detailed breakdown of structural participation and cardinality constraints")

    rels = [
        ("HOSTEL ──(1 : N)── ROOM", "One-to-Many (1:M)", [
            "One Hostel contains multiple physical Rooms.",
            "Each Room belongs to exactly ONE Hostel.",
            "Participation: Total on Room side (every room must belong to a hostel); Partial on Hostel (a newly created hostel might temporarily have zero rooms)."
        ], C_PURPLE_PRIMARY),
        ("ROOM ──(1 : N)── STUDENT", "One-to-Many (1:M)", [
            "One Room can house multiple Students (shared occupancy: 2-bed, 3-bed).",
            "Each Student is assigned to exactly ONE Room.",
            "Enforces that students have a valid registered residence within the college campus."
        ], C_PURPLE_LIGHT),
        ("HOSTEL ──(1 : N)── WARDEN", "One-to-Many (1:M)", [
            "A Hostel can have one or more Wardens overseeing shifts and welfare.",
            "Each Warden is assigned to manage exactly ONE designated Hostel.",
            "Ensures wardens only see complaints and students from their assigned hostel."
        ], C_MINT),
        ("STUDENT ──(1 : N)── COMPLAINT", "One-to-Many (1:M)", [
            "One Student can lodge multiple Complaints over their academic stay.",
            "Each Complaint is lodged by exactly ONE authenticated Student.",
            "Maintains full traceability: who submitted, their room, and contact phone."
        ], C_AMBER),
        ("WORKER ──(1 : N)── COMPLAINT", "Zero-or-One to Many (0..1 : M)", [
            "A Worker can be assigned to multiple maintenance Complaints over time.",
            "A Complaint is assigned to at most ONE Worker at any given time.",
            "`worker_id` is NULLable upon initial submission until the warden assigns it."
        ], C_ROSE)
    ]

    card_w = 5.7
    card_h = 2.3
    coords = [(0.8, 1.9), (6.8, 1.9), (0.8, 4.5), (6.8, 4.5)]
    for idx in range(4):
        title, card_type, pts, color = rels[idx]
        x, y = coords[idx]
        c = add_card(s8, x, y, card_w, card_h)
        tf = c.text_frame
        tf.word_wrap = True
        pt = tf.paragraphs[0]
        pt.text = f"{title}  [{card_type}]"
        pt.font.size = Pt(11)
        pt.font.bold = True
        pt.font.color.rgb = color
        for p in pts:
            pp = tf.add_paragraph()
            pp.text = f"• {p}"
            pp.font.size = Pt(8.5)
            pp.font.color.rgb = C_TEXT_MUTED

    # 5th relationship spanning bottom notes
    c5 = add_card(s8, 0.8, 6.1, 11.733, 0.8)
    tf5 = c5.text_frame
    tf5.word_wrap = True
    p5 = tf5.paragraphs[0]
    p5.text = "WORKER ──(0..1 : M)── COMPLAINT: Optional participation on Worker side. When a complaint is 'Submitted', worker_id is NULL. When assigned by Warden, foreign key is populated with valid worker_id."
    p5.font.size = Pt(9.5)
    p5.font.bold = True
    p5.font.color.rgb = C_TEXT_DARK

    add_notes(s8, """
Slide 8 explains the exact cardinalities between our entities.
All major relationships follow the 1-to-Many (1:N) pattern:
1. One hostel houses many rooms, but each room belongs to only one hostel.
2. One room accommodates multiple students (supporting shared hostel accommodation), but each student belongs to only one room.
3. One hostel has wardens appointed to supervise it, but each warden oversees one specific hostel.
4. One student can lodge multiple complaints over time, but every complaint traces back to exactly one student.
5. Finally, the Worker-Complaint relationship is 1:N with optional participation: when a complaint is first submitted, worker_id is NULL. Once the warden reviews and assigns a worker, the foreign key points to a valid worker record.
    """)

    print("Building Slide 9: Database Creation Using SQLite (DDL)...")
    # -------------------------------------------------------------
    # SLIDE 9: DATABASE CREATION USING SQLITE (DDL)
    # -------------------------------------------------------------
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s9, C_PAGE_BG)
    add_header(s9, "Physical Implementation", "Database Creation Using SQLite (DDL)", "Authentic SQL DDL scripts from schema.sql establishing tables, constraints, and cascades")

    # Left: Code Block
    c_code = add_card(s9, 0.8, 1.9, 6.8, 4.9, bg_color=C_CODE_BG, border_color=RGBColor(80, 70, 110))
    tf_c = c_code.text_frame
    tf_c.word_wrap = True
    p_code = tf_c.paragraphs[0]
    p_code.text = "SQL DDL: schema.sql (Verbatim Implementation)"
    p_code.font.size = Pt(10)
    p_code.font.bold = True
    p_code.font.color.rgb = C_PURPLE_LIGHT

    code_lines = [
        "-- Enable Foreign Keys in SQLite Engine",
        "PRAGMA foreign_keys = ON;",
        "",
        "CREATE TABLE Hostel (",
        "    hostel_id INTEGER PRIMARY KEY AUTOINCREMENT,",
        "    hostel_name TEXT NOT NULL UNIQUE,",
        "    location TEXT NOT NULL, address TEXT NOT NULL,",
        "    hostel_type TEXT NOT NULL",
        ");",
        "",
        "CREATE TABLE Room (",
        "    room_id INTEGER PRIMARY KEY AUTOINCREMENT,",
        "    room_no TEXT NOT NULL, room_type TEXT NOT NULL,",
        "    hostel_id INTEGER NOT NULL,",
        "    UNIQUE (hostel_id, room_no),",
        "    FOREIGN KEY (hostel_id) REFERENCES Hostel(hostel_id)",
        ");",
        "",
        "CREATE TABLE Complaint (",
        "    complaint_id INTEGER PRIMARY KEY AUTOINCREMENT,",
        "    student_id INTEGER NOT NULL,",
        "    category TEXT NOT NULL, description TEXT NOT NULL,",
        "    status TEXT NOT NULL DEFAULT 'Submitted',",
        "    worker_id INTEGER DEFAULT NULL,",
        "    submitted_date TEXT NOT NULL,",
        "    FOREIGN KEY (student_id) REFERENCES Student(student_id),",
        "    FOREIGN KEY (worker_id) REFERENCES Worker(worker_id)",
        ");"
    ]
    for cl in code_lines:
        pcl = tf_c.add_paragraph()
        pcl.text = cl
        pcl.font.size = Pt(8)
        pcl.font.name = "Consolas"
        if "PRAGMA" in cl or "CREATE TABLE" in cl or "PRIMARY KEY" in cl or "FOREIGN KEY" in cl:
            pcl.font.color.rgb = C_MINT
        elif "--" in cl:
            pcl.font.color.rgb = RGBColor(140, 130, 170)
        else:
            pcl.font.color.rgb = C_CODE_TEXT

    # Right: Technical Explanations
    c_right = add_card(s9, 7.9, 1.9, 4.6, 4.9)
    tf_r = c_right.text_frame
    tf_r.word_wrap = True
    p_rt = tf_r.paragraphs[0]
    p_rt.text = "DDL ARCHITECTURAL HIGHLIGHTS"
    p_rt.font.size = Pt(11)
    p_rt.font.bold = True
    p_rt.font.color.rgb = C_PURPLE_PRIMARY

    ddl_notes = [
        ("PRAGMA foreign_keys = ON:", "SQLite disables foreign key checks by default for backward compatibility. Our schema and application explicitly enable it on every connection to preserve referential integrity."),
        ("INTEGER PRIMARY KEY AUTOINCREMENT:", "Provides 64-bit monotonically increasing integer keys. Fast B-tree index lookup and zero key collision."),
        ("Composite UNIQUE (hostel_id, room_no):", "Ensures Room '101' can exist simultaneously in Men's Hostel and Ladies Hostel without collision, but cannot be duplicated within the same hostel."),
        ("DEFAULT 'Submitted':", "Guarantees that newly created complaints automatically enter the initial lifecycle stage without requiring redundant parameter passing.")
    ]
    for lbl, txt in ddl_notes:
        pl = tf_r.add_paragraph()
        pl.text = f"\n▪ {lbl}"
        pl.font.size = Pt(10)
        pl.font.bold = True
        pl.font.color.rgb = C_TEXT_DARK
        pt = tf_r.add_paragraph()
        pt.text = txt
        pt.font.size = Pt(9)
        pt.font.color.rgb = C_TEXT_MUTED

    add_notes(s9, """
Slide 9 displays our actual SQLite DDL code from schema.sql.
SQLite is an embedded relational database engine. By default, SQLite has foreign key checking disabled for backward compatibility.
Therefore, the first command in our schema and inside our Python connection factory is `PRAGMA foreign_keys = ON;`.
Notice how we create tables:
1. `INTEGER PRIMARY KEY AUTOINCREMENT` for fast row retrieval.
2. `UNIQUE (hostel_id, room_no)`: this composite unique constraint is vital. It permits room number 101 to exist in both Men's Hostel and Ladies Hostel, while preventing duplicate room 101s within the same hostel.
3. Default constraints like `DEFAULT 'Submitted'` automatically enforce initial lifecycle state.
    """)

    print("Building Slide 10: Database Normalization Analysis...")
    # -------------------------------------------------------------
    # SLIDE 10: DATABASE NORMALIZATION ANALYSIS
    # -------------------------------------------------------------
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s10, C_PAGE_BG)
    add_header(s10, "Relational Theory", "Database Normalization: 1NF, 2NF, 3NF & BCNF", "Formal proof that HostelCare database schema satisfies 3NF and Boyce-Codd Normal Form")

    # 4 Normal Form Cards
    nfs = [
        ("FIRST NORMAL FORM (1NF)", "Atomic Values & Flat Tuples", [
            "Every column in all 6 tables contains atomic (indivisible) scalar values.",
            "No multi-valued attributes or repeating groups (e.g. phone numbers are single strings, addresses are atomic).",
            "Each table has a clearly designated primary key column (e.g., `student_id`)."
        ], C_PURPLE_PRIMARY),
        ("SECOND NORMAL FORM (2NF)", "No Partial Functional Dependencies", [
            "All tables are already in 1NF.",
            "All non-key attributes are fully functionally dependent on the entire primary key.",
            "In tables with single-column PKs (e.g., `Room`), partial dependency is mathematically impossible. In `(hostel_id, room_no)`, attributes depend on the full key."
        ], C_PURPLE_LIGHT),
        ("THIRD NORMAL FORM (3NF)", "No Transitive Functional Dependencies", [
            "All tables are already in 2NF.",
            "No non-key attribute is transitively dependent on another non-key attribute (X → Y → Z).",
            "Hostel addresses are stored in `Hostel`, not repeated in `Student` or `Complaint`. Worker addresses are stored in `Worker`. Zero redundancy."
        ], C_MINT),
        ("BOYCE-CODD NORMAL FORM (BCNF)", "Strict Determinant Rule", [
            "For every non-trivial functional dependency X → Y in all relations, X is a superkey.",
            "In `Student`, dependencies are `student_id → ALL`, `admission_no → ALL`, and `username → ALL`. All determinants are candidate keys.",
            "Guarantees 100% elimination of Insertion, Deletion, and Update anomalies."
        ], C_AMBER)
    ]

    card_w = 5.7
    card_h = 2.4
    coords = [(0.8, 1.9), (6.8, 1.9), (0.8, 4.5), (6.8, 4.5)]
    for idx in range(4):
        title, sub, pts, color = nfs[idx]
        x, y = coords[idx]
        c = add_card(s10, x, y, card_w, card_h)
        tf = c.text_frame
        tf.word_wrap = True
        pt = tf.paragraphs[0]
        pt.text = title
        pt.font.size = Pt(11.5)
        pt.font.bold = True
        pt.font.color.rgb = color
        ps = tf.add_paragraph()
        ps.text = sub
        ps.font.size = Pt(10)
        ps.font.bold = True
        ps.font.color.rgb = C_TEXT_DARK
        for p in pts:
            pp = tf.add_paragraph()
            pp.text = f"• {p}"
            pp.font.size = Pt(8.5)
            pp.font.color.rgb = C_TEXT_MUTED

    add_notes(s10, """
In DBMS academic evaluation, normalization is a crucial topic.
We systematically evaluated the HostelCare schema across 1NF, 2NF, 3NF, and BCNF:
- 1NF: All attributes hold atomic values. There are no composite arrays or comma-separated lists.
- 2NF: There are no partial dependencies because every table utilizes a surrogate primary key (`INTEGER PRIMARY KEY AUTOINCREMENT`), meaning every non-prime attribute depends on the whole key.
- 3NF: There are no transitive dependencies. For instance, hostel location is not stored in the Student table; worker details are not stored inside the Complaint table. Everything is separated into its own entity.
- BCNF: In every relation, every determinant is a superkey. For example, in Student, candidate keys like admission_no and username uniquely determine all other attributes.
Therefore, HostelCare is free from insertion, deletion, and update anomalies.
    """)

    print("Building Slide 11: SQL CRUD Operations...")
    # -------------------------------------------------------------
    # SLIDE 11: SQL CRUD OPERATIONS IN HOSTELCARE
    # -------------------------------------------------------------
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s11, C_PAGE_BG)
    add_header(s11, "Database Operations", "Core SQL CRUD Operations in HostelCare", "Real parameterized SQL queries executed by the application backend for everyday operations")

    cruds = [
        ("CREATE (INSERT)", "LODGING A NEW COMPLAINT", [
            "INSERT INTO Complaint (",
            "    student_id, category, description, status, submitted_date",
            ") VALUES (?, ?, ?, 'Submitted', ?);",
            "• Parameterized insertion prevents SQL injection.",
            "• Records student_id from current session and current timestamp."
        ], C_PURPLE_PRIMARY),
        ("READ (SELECT)", "FETCHING PENDING WORK ORDERS", [
            "SELECT c.complaint_id, c.category, c.description, c.submitted_date,",
            "       s.student_name, s.phone_no, r.room_no",
            "FROM Complaint c",
            "JOIN Student s ON c.student_id = s.student_id",
            "JOIN Room r ON s.room_id = r.room_id",
            "WHERE r.hostel_id = ? AND c.status = 'Submitted';"
        ], C_MINT),
        ("UPDATE (UPDATE)", "WARDEN WORKER ASSIGNMENT", [
            "UPDATE Complaint",
            "SET worker_id = ?, visit_date = ?, status = 'Worker Assigned'",
            "WHERE complaint_id = ?;",
            "• Transitions complaint state to 'Worker Assigned'.",
            "• Records assigned maintenance worker and scheduled visit date."
        ], C_AMBER),
        ("DELETE (DELETE)", "SAFE WORKER DELETION WITH GUARDRAIL", [
            "-- Guard: Verify worker has zero assigned complaints first",
            "SELECT COUNT(*) FROM Complaint WHERE worker_id = ?;",
            "-- If count == 0, safe execution:",
            "DELETE FROM Worker WHERE worker_id = ?;",
            "• Protects referential integrity; rejects deletion if tasks exist."
        ], C_ROSE)
    ]

    card_w = 5.7
    card_h = 2.4
    coords = [(0.8, 1.9), (6.8, 1.9), (0.8, 4.5), (6.8, 4.5)]
    for idx in range(4):
        op, desc, q_lines, color = cruds[idx]
        x, y = coords[idx]
        c = add_card(s11, x, y, card_w, card_h)
        tf = c.text_frame
        tf.word_wrap = True
        pt = tf.paragraphs[0]
        pt.text = f"{op} — {desc}"
        pt.font.size = Pt(11)
        pt.font.bold = True
        pt.font.color.rgb = color
        for ql in q_lines:
            pq = tf.add_paragraph()
            pq.text = ql
            pq.font.size = Pt(8.5)
            if "INSERT" in ql or "SELECT" in ql or "UPDATE" in ql or "DELETE" in ql or "FROM" in ql or "WHERE" in ql:
                pq.font.name = "Consolas"
                pq.font.bold = True
                pq.font.color.rgb = C_TEXT_DARK
            else:
                pq.font.color.rgb = C_TEXT_MUTED

    add_notes(s11, """
Slide 11 shows the four foundational CRUD operations implemented in HostelCare.
1. CREATE: An INSERT query executed when a student logs a new grievance. Notice the use of '?' placeholders which prevents SQL injection attacks.
2. READ: A multi-table SELECT query that fetches pending complaints specifically for the warden's assigned hostel.
3. UPDATE: An UPDATE query that modifies complaint status to 'Worker Assigned', attaching worker_id and visit_date.
4. DELETE: In our application, we implement referential protection. Before deleting a worker, the backend executes a count query to ensure the worker has no active complaints assigned. If count > 0, the operation is blocked with a friendly warning.
    """)

    print("Building Slide 12: Advanced SQL: Multi-Table JOIN Queries...")
    # -------------------------------------------------------------
    # SLIDE 12: ADVANCED SQL: MULTI-TABLE JOIN QUERIES
    # -------------------------------------------------------------
    s12 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s12, C_PAGE_BG)
    add_header(s12, "Advanced SQL", "Relational Queries: Multi-Table JOIN Operations", "Extracting unified operational views across Complaint, Student, Room, Hostel, and Worker")

    # Left Card: Complex Join Query
    c_jq = add_card(s12, 0.8, 1.9, 6.8, 4.9, bg_color=C_CODE_BG, border_color=RGBColor(80, 70, 110))
    tf_jq = c_jq.text_frame
    tf_jq.word_wrap = True
    p_jt = tf_jq.paragraphs[0]
    p_jt.text = "WARDEN DASHBOARD: 5-TABLE RELATIONAL QUERY"
    p_jt.font.size = Pt(10)
    p_jt.font.bold = True
    p_jt.font.color.rgb = C_PURPLE_LIGHT

    join_code = [
        "SELECT ",
        "    c.complaint_id, c.category, c.description, c.status,",
        "    c.submitted_date, c.visit_date, c.work_completed_date,",
        "    c.resolution_details, c.student_feedback,",
        "    s.student_name, s.phone_no AS student_phone,",
        "    r.room_no, h.hostel_name,",
        "    w.worker_name, w.phone_no AS worker_phone",
        "FROM Complaint c",
        "INNER JOIN Student s ON c.student_id = s.student_id",
        "INNER JOIN Room r ON s.room_id = r.room_id",
        "INNER JOIN Hostel h ON r.hostel_id = h.hostel_id",
        "LEFT JOIN Worker w ON c.worker_id = w.worker_id",
        "WHERE h.hostel_id = ?",
        "ORDER BY c.complaint_id DESC;"
    ]
    for jl in join_code:
        pjl = tf_jq.add_paragraph()
        pjl.text = jl
        pjl.font.size = Pt(8.5)
        pjl.font.name = "Consolas"
        if any(k in jl for k in ["SELECT", "FROM", "INNER JOIN", "LEFT JOIN", "WHERE", "ORDER BY"]):
            pjl.font.color.rgb = C_MINT
        else:
            pjl.font.color.rgb = C_CODE_TEXT

    # Right Card: Join Anatomy & Explanation
    c_ja = add_card(s12, 7.9, 1.9, 4.6, 4.9)
    tf_ja = c_ja.text_frame
    tf_ja.word_wrap = True
    p_jat = tf_ja.paragraphs[0]
    p_jat.text = "RELATIONAL JOIN ANATOMY"
    p_jat.font.size = Pt(11)
    p_jat.font.bold = True
    p_jat.font.color.rgb = C_PURPLE_PRIMARY

    join_exps = [
        ("INNER JOIN Student s:", "Connects each complaint to its author. Since `student_id` is NOT NULL, every complaint strictly resolves to a student record."),
        ("INNER JOIN Room r & Hostel h:", "Traverses the relational hierarchy from Student → Room → Hostel to extract room number and verify which hostel the complaint originated from."),
        ("LEFT JOIN Worker w:", "CRITICAL DESIGN CHOICE: A newly submitted complaint has `worker_id = NULL`. Using an INNER JOIN would omit unassigned complaints! The `LEFT JOIN` preserves all complaints while including worker details if assigned."),
        ("WHERE h.hostel_id = ?:", "Enforces multi-tenant hostel isolation so a warden only inspects complaints filed by residents of their own hostel.")
    ]
    for lbl, txt in join_exps:
        pl = tf_ja.add_paragraph()
        pl.text = f"\n▪ {lbl}"
        pl.font.size = Pt(9.5)
        pl.font.bold = True
        pl.font.color.rgb = C_TEXT_DARK
        pt = tf_ja.add_paragraph()
        pt.text = txt
        pt.font.size = Pt(8.5)
        pt.font.color.rgb = C_TEXT_MUTED

    add_notes(s12, """
Slide 12 demonstrates advanced SQL querying using multi-table JOINs.
To display the Warden's complaint dashboard, we need details scattered across five separate tables:
Complaint, Student, Room, Hostel, and Worker.
We use INNER JOINs to traverse from Complaint to Student, from Student to Room, and from Room to Hostel.
However, note the crucial use of `LEFT JOIN Worker w`.
Why a LEFT JOIN?
Because when a student first submits a complaint, no worker has been assigned yet, so worker_id is NULL.
If we had used an INNER JOIN, all newly submitted complaints would vanish from the warden's screen!
The LEFT JOIN ensures that unassigned complaints are safely returned with worker columns as NULL.
    """)

    print("Building Slide 13: Advanced SQL: Aggregate Functions...")
    # -------------------------------------------------------------
    # SLIDE 13: ADVANCED SQL: AGGREGATE FUNCTIONS & SUMMARIES
    # -------------------------------------------------------------
    s13 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s13, C_PAGE_BG)
    add_header(s13, "Data Aggregation", "SQL Aggregate Functions & Statistical Summaries", "Harnessing COUNT(), GROUP BY, and HAVING to compute dashboard key performance indicators")

    aggs = [
        ("1. COMPLAINT STATUS SUMMARY", "KPI METRIC COUNTERS", [
            "SELECT status, COUNT(*) AS count",
            "FROM Complaint",
            "WHERE student_id = ?",
            "GROUP BY status;",
            "• Powers the Student Dashboard KPI cards (Submitted, In Progress, Resolved).",
            "• Eliminates multiple round-trip queries by aggregating in a single SQL scan."
        ], C_PURPLE_PRIMARY),
        ("2. CATEGORY BREAKDOWN METRICS", "ADMIN ANALYTICAL CHARTS", [
            "SELECT category, COUNT(complaint_id) AS total_complaints",
            "FROM Complaint",
            "GROUP BY category",
            "ORDER BY total_complaints DESC;",
            "• Identifies highest maintenance categories (e.g. Electrical vs Plumbing).",
            "• Enables management to procure maintenance inventory proactively."
        ], C_MINT),
        ("3. WORKER WORKLOAD MONITORING", "DISPATCH LOAD BALANCING", [
            "SELECT w.worker_id, w.worker_name, w.phone_no,",
            "       COUNT(c.complaint_id) AS active_tasks",
            "FROM Worker w",
            "LEFT JOIN Complaint c ON w.worker_id = c.worker_id",
            "WHERE c.status != 'Resolved' OR c.status IS NULL",
            "GROUP BY w.worker_id;",
            "• Displays real-time workload so wardens do not overburden one technician."
        ], C_AMBER)
    ]

    for idx, (title, sub, lines, color) in enumerate(aggs):
        x = 0.8 + idx * 4.0
        c = add_card(s13, x, 1.9, 3.7, 4.9)
        tf = c.text_frame
        tf.word_wrap = True
        pt = tf.paragraphs[0]
        pt.text = title
        pt.font.size = Pt(11)
        pt.font.bold = True
        pt.font.color.rgb = color
        ps = tf.add_paragraph()
        ps.text = sub
        ps.font.size = Pt(9.5)
        ps.font.bold = True
        ps.font.color.rgb = C_TEXT_DARK
        for l in lines:
            pl = tf.add_paragraph()
            pl.text = l
            pl.font.size = Pt(8.5)
            if any(k in l for k in ["SELECT", "FROM", "WHERE", "GROUP BY", "ORDER BY", "COUNT"]):
                pl.font.name = "Consolas"
                pl.font.bold = True
                pl.font.color.rgb = C_TEXT_DARK
            else:
                pl.font.color.rgb = C_TEXT_MUTED

    add_notes(s13, """
Slide 13 highlights how SQL aggregate functions power our dashboards.
Instead of pulling raw rows and calculating totals in Python, we offload aggregation directly to SQLite's query engine:
1. `COUNT(*) GROUP BY status` generates real-time counters for the student dashboard.
2. `COUNT(complaint_id) GROUP BY category` allows the admin to view which maintenance category experiences the highest volume of failures.
3. The worker workload query aggregates how many unresolved tasks are currently assigned to each technician, ensuring wardens can balance workloads fairly.
    """)

    print("Building Slide 14: Relational Integrity Constraints...")
    # -------------------------------------------------------------
    # SLIDE 14: RELATIONAL INTEGRITY CONSTRAINTS
    # -------------------------------------------------------------
    s14 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s14, C_PAGE_BG)
    add_header(s14, "Integrity Mechanisms", "Relational Integrity Constraints & Rules", "Enforcing entity, referential, domain, and user-defined constraints in SQLite")

    constraints = [
        ("ENTITY INTEGRITY", "PRIMARY KEYS", [
            "Every table possesses a surrogate Primary Key: `INTEGER PRIMARY KEY AUTOINCREMENT`.",
            "Guarantees every tuple is uniquely identifiable.",
            "Null primary keys are strictly prohibited by SQLite engine."
        ], C_PURPLE_PRIMARY),
        ("REFERENTIAL INTEGRITY", "FOREIGN KEYS", [
            "Enforces foreign key relationships (`PRAGMA foreign_keys = ON;`).",
            "Child tuples cannot reference nonexistent parent records.",
            "Deleting a Hostel or Worker with active foreign key references is rejected by the database."
        ], C_MINT),
        ("DOMAIN INTEGRITY", "DATA TYPES & NOT NULL", [
            "`NOT NULL` constraints on names, usernames, and dates.",
            "Hostel types restricted to domain: `'Boys'` / `'Girls'`.",
            "Semesters constrained to numeric academic terms (1 through 8)."
        ], C_AMBER),
        ("ENTERPRISE / UNIQUE", "COMPOSITE CANDIDATE KEYS", [
            "`UNIQUE(admission_no)`: Prevents multiple students with same college ID.",
            "`UNIQUE(username)`: Prohibits duplicate login credentials.",
            "`UNIQUE(hostel_id, room_no)`: Ensures room number uniqueness per hostel."
        ], C_ROSE)
    ]

    card_w = 5.7
    card_h = 2.4
    coords = [(0.8, 1.9), (6.8, 1.9), (0.8, 4.5), (6.8, 4.5)]
    for idx in range(4):
        title, sub, pts, color = constraints[idx]
        x, y = coords[idx]
        c = add_card(s14, x, y, card_w, card_h)
        tf = c.text_frame
        tf.word_wrap = True
        pt = tf.paragraphs[0]
        pt.text = title
        pt.font.size = Pt(11.5)
        pt.font.bold = True
        pt.font.color.rgb = color
        ps = tf.add_paragraph()
        ps.text = sub
        ps.font.size = Pt(10)
        ps.font.bold = True
        ps.font.color.rgb = C_TEXT_DARK
        for p in pts:
            pp = tf.add_paragraph()
            pp.text = f"• {p}"
            pp.font.size = Pt(8.5)
            pp.font.color.rgb = C_TEXT_MUTED

    add_notes(s14, """
Integrity constraints ensure database correctness and consistency.
In HostelCare, we enforce four classical levels of database integrity:
1. Entity Integrity: Every table has an autoincrementing primary key, ensuring no duplicate or null records.
2. Referential Integrity: Foreign keys connect rooms to hostels, students to rooms, and complaints to students and workers. SQLite's foreign key pragma actively prevents orphan records.
3. Domain Integrity: Fields like student name, admission number, and category are marked NOT NULL, while hostel types are constrained to valid domains.
4. Enterprise and Unique Constraints: Composite uniqueness on (hostel_id, room_no) prevents duplicate room allocations, while unique constraints on admission_no and username guarantee login security.
    """)

    print("Building Slide 15: Transaction Management & ACID...")
    # -------------------------------------------------------------
    # SLIDE 15: TRANSACTION MANAGEMENT & ACID PROPERTIES
    # -------------------------------------------------------------
    s15 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s15, C_PAGE_BG)
    add_header(s15, "Transaction Processing", "Transaction Management & ACID Properties", "Ensuring data consistency and crash recovery in multi-user maintenance workflows")

    # Left: ACID breakdown
    c_acid = add_card(s15, 0.8, 1.9, 5.7, 4.9)
    tf_a = c_acid.text_frame
    tf_a.word_wrap = True
    p_at = tf_a.paragraphs[0]
    p_at.text = "ACID PRINCIPLES IN HOSTELCARE"
    p_at.font.size = Pt(11)
    p_at.font.bold = True
    p_at.font.color.rgb = C_PURPLE_PRIMARY

    acid_items = [
        ("ATOMICITY (All-or-Nothing):", "During work completion, updating the complaint status, recording the completion timestamp, and logging resolution details occur as an indivisible atomic unit. If any step fails, the entire transaction is rolled back."),
        ("CONSISTENCY (Valid States Only):", "Transitions move the database strictly from one valid state to another without violating foreign key or domain rules."),
        ("ISOLATION (Independent Execution):", "Concurrent transactions executed by students lodging complaints and wardens updating assignments do not interfere. SQLite handles transactions in serialized isolation."),
        ("DURABILITY (Permanent Persistence):", "Once `connection.commit()` succeeds, changes are flushed to the disk storage `hostelcare.db`, surviving server reboots.")
    ]
    for lbl, txt in acid_items:
        pl = tf_a.add_paragraph()
        pl.text = f"\n▪ {lbl}"
        pl.font.size = Pt(9.5)
        pl.font.bold = True
        pl.font.color.rgb = C_TEXT_DARK
        pt = tf_a.add_paragraph()
        pt.text = txt
        pt.font.size = Pt(8.5)
        pt.font.color.rgb = C_TEXT_MUTED

    # Right: Python code snippet showing COMMIT and ROLLBACK
    c_acode = add_card(s15, 6.8, 1.9, 5.7, 4.9, bg_color=C_CODE_BG, border_color=RGBColor(80, 70, 110))
    tf_ac = c_acode.text_frame
    tf_ac.word_wrap = True
    p_act = tf_ac.paragraphs[0]
    p_act.text = "TRANSACTION CONTROL IN app.py"
    p_act.font.size = Pt(10)
    p_act.font.bold = True
    p_act.font.color.rgb = C_PURPLE_LIGHT

    t_code = [
        "# Real snippet from warden_complete_work() in app.py",
        "connection = get_db_connection()",
        "cursor = connection.cursor()",
        "",
        "try:",
        "    # Begin atomic transaction block",
        "    cursor.execute('''",
        "        UPDATE Complaint",
        "        SET status = 'Work Completed',",
        "            work_completed_date = ?,",
        "            resolution_details = ?",
        "        WHERE complaint_id = ? AND status != 'Resolved'",
        "    ''', (completion_date, resolution_notes, complaint_id))",
        "",
        "    # Explicit Commit to persist changes",
        "    connection.commit()",
        "    flash('Work marked as completed successfully!', 'success')",
        "",
        "except sqlite3.Error as e:",
        "    # Rollback guarantees Atomicity on database error",
        "    connection.rollback()",
        "    flash('Database error occurred: ' + str(e), 'danger')",
        "",
        "finally:",
        "    connection.close()"
    ]
    for tl in t_code:
        ptl = tf_ac.add_paragraph()
        ptl.text = tl
        ptl.font.size = Pt(8)
        ptl.font.name = "Consolas"
        if any(k in tl for k in ["try:", "except", "commit()", "rollback()", "finally:"]):
            ptl.font.color.rgb = C_MINT
        elif "#" in tl:
            ptl.font.color.rgb = RGBColor(140, 130, 170)
        else:
            ptl.font.color.rgb = C_CODE_TEXT

    add_notes(s15, """
Slide 15 addresses Transaction Management and ACID properties.
In database management systems, transactions must guarantee Atomicity, Consistency, Isolation, and Durability.
On the right, you can see our real Python transaction block from app.py.
When a warden marks a complaint as completed:
The query updates the status, records the work_completed_date, and logs resolution remarks.
All statements execute inside a Python `try...except` block.
If the operation succeeds, `connection.commit()` writes changes permanently to disk, satisfying Durability.
If any database error occurs, `connection.rollback()` reverts all partial modifications, guaranteeing Atomicity.
    """)

    print("Building Slide 16: Python-Flask & SQLite Integration...")
    # -------------------------------------------------------------
    # SLIDE 16: PYTHON-FLASK & SQLITE INTEGRATION
    # -------------------------------------------------------------
    s16 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s16, C_PAGE_BG)
    add_header(s16, "Backend Architecture", "Python-Flask & SQLite Database Integration", "Connection lifecycles, Row factory mapping, and parameterized SQL query execution")

    # Left: get_db_connection code
    c_conn = add_card(s16, 0.8, 1.9, 6.0, 4.9, bg_color=C_CODE_BG, border_color=RGBColor(80, 70, 110))
    tf_co = c_conn.text_frame
    tf_co.word_wrap = True
    p_cot = tf_co.paragraphs[0]
    p_cot.text = "DATABASE CONNECTION FACTORY (app.py)"
    p_cot.font.size = Pt(10)
    p_cot.font.bold = True
    p_cot.font.color.rgb = C_PURPLE_LIGHT

    conn_code = [
        "import sqlite3",
        "DATABASE = 'hostelcare.db'",
        "",
        "def get_db_connection():",
        "    '''Creates an isolated SQLite connection with FK pragma'''",
        "    connection = sqlite3.connect(DATABASE)",
        "    ",
        "    # Enables dictionary-like row attribute access",
        "    connection.row_factory = sqlite3.Row",
        "    ",
        "    # Enforce SQLite foreign key validation",
        "    connection.execute('PRAGMA foreign_keys = ON;')",
        "    ",
        "    return connection",
        "",
        "# Example Route Usage:",
        "@app.route('/student/complaints')",
        "@student_required",
        "def view_complaints():",
        "    conn = get_db_connection()",
        "    complaints = conn.execute(",
        "        'SELECT * FROM Complaint WHERE student_id = ?',",
        "        (session['student_id'],)",
        "    ).fetchall()",
        "    conn.close()",
        "    return render_template('dashboard.html', complaints=complaints)"
    ]
    for cl in conn_code:
        pcl = tf_co.add_paragraph()
        pcl.text = cl
        pcl.font.size = Pt(8)
        pcl.font.name = "Consolas"
        if any(k in cl for k in ["def ", "return ", "import ", "@app.", "connection.row_factory"]):
            pcl.font.color.rgb = C_MINT
        elif "#" in cl or "'''" in cl:
            pcl.font.color.rgb = RGBColor(140, 130, 170)
        else:
            pcl.font.color.rgb = C_CODE_TEXT

    # Right: Integration Key Points
    c_int = add_card(s16, 7.1, 1.9, 5.4, 4.9)
    tf_i = c_int.text_frame
    tf_i.word_wrap = True
    p_it = tf_i.paragraphs[0]
    p_it.text = "INTEGRATION MECHANISMS"
    p_it.font.size = Pt(11)
    p_it.font.bold = True
    p_it.font.color.rgb = C_PURPLE_PRIMARY

    int_points = [
        ("connection.row_factory = sqlite3.Row:", "Converts raw tuple results into accessible key-value dictionaries. Allows templates to access `complaint['status']` cleanly rather than cryptic integer indices (`complaint[4]`)."),
        ("Per-Request Connection Isolation:", "Connections are opened per HTTP request and explicitly closed in `finally` blocks, eliminating connection leaks and database lock contention."),
        ("SQL Injection Prevention:", "All user inputs (usernames, passwords, dates) are supplied via parameter tuples `(val1, val2)`. SQLite automatically escapes malicious SQL inputs (e.g., `' OR '1'='1`)."),
        ("Render Cloud Portability:", "SQLite stores the entire relational database in a single portable file (`hostelcare.db`), making it ideal for cloud deployment on Render.")
    ]
    for lbl, txt in int_points:
        pl = tf_i.add_paragraph()
        pl.text = f"\n▪ {lbl}"
        pl.font.size = Pt(9.5)
        pl.font.bold = True
        pl.font.color.rgb = C_TEXT_DARK
        pt = tf_i.add_paragraph()
        pt.text = txt
        pt.font.size = Pt(8.5)
        pt.font.color.rgb = C_TEXT_MUTED

    add_notes(s16, """
Slide 16 explains how our Python Flask application talks to the SQLite database.
At the center is our helper function `get_db_connection()`.
Notice three crucial architectural decisions:
1. `connection.row_factory = sqlite3.Row`: This maps SQL result tuples into dictionary-like objects, allowing Jinja templates to access columns by name rather than index.
2. `PRAGMA foreign_keys = ON`: Executed on every connection to ensure SQLite rigorously validates foreign keys.
3. Parameterized queries: When querying complaints for a student, we pass `(session['student_id'],)` as a parameter tuple. This guarantees complete protection against SQL injection attacks.
    """)

    print("Building Slide 17: Backend Code Implementation...")
    # -------------------------------------------------------------
    # SLIDE 17: BACKEND CODE IMPLEMENTATION: LIFECYCLE & SECURITY
    # -------------------------------------------------------------
    s17 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s17, C_PAGE_BG)
    add_header(s17, "Code Implementation", "Security & Complaint Lifecycle State Machine", "Cryptographic password hashing and multi-step complaint state transitions")

    # Left: Security Code
    c_sec = add_card(s17, 0.8, 1.9, 5.7, 4.9, bg_color=C_CODE_BG, border_color=RGBColor(80, 70, 110))
    tf_sc = c_sec.text_frame
    tf_sc.word_wrap = True
    p_sct = tf_sc.paragraphs[0]
    p_sct.text = "SECURITY: PASSWORD HASHING (app.py)"
    p_sct.font.size = Pt(10)
    p_sct.font.bold = True
    p_sct.font.color.rgb = C_PURPLE_LIGHT

    sec_code = [
        "from werkzeug.security import (",
        "    generate_password_hash,",
        "    check_password_hash",
        ")",
        "",
        "# Secure Registration",
        "hashed_pwd = generate_password_hash(",
        "    raw_password,",
        "    method='pbkdf2:sha256'",
        ")",
        "cursor.execute('''",
        "    INSERT INTO Student (..., password_hash)",
        "    VALUES (..., ?)",
        "''', (..., hashed_pwd))",
        "",
        "# Secure Authentication",
        "user = cursor.execute('''",
        "    SELECT student_id, password_hash",
        "    FROM Student WHERE username = ?",
        "''', (username,)).fetchone()",
        "",
        "if user and check_password_hash(user['password_hash'], raw_password):",
        "    session['student_id'] = user['student_id']",
        "    session['role'] = 'student'"
    ]
    for sl in sec_code:
        psl = tf_sc.add_paragraph()
        psl.text = sl
        psl.font.size = Pt(8)
        psl.font.name = "Consolas"
        if any(k in sl for k in ["generate_password_hash", "check_password_hash", "if ", "session"]):
            psl.font.color.rgb = C_MINT
        elif "#" in sl:
            psl.font.color.rgb = RGBColor(140, 130, 170)
        else:
            psl.font.color.rgb = C_CODE_TEXT

    # Right: State Machine
    c_sm = add_card(s17, 6.8, 1.9, 5.7, 4.9)
    tf_sm = c_sm.text_frame
    tf_sm.word_wrap = True
    p_smt = tf_sm.paragraphs[0]
    p_smt.text = "COMPLAINT LIFECYCLE STATE MACHINE"
    p_smt.font.size = Pt(11)
    p_smt.font.bold = True
    p_smt.font.color.rgb = C_PURPLE_PRIMARY

    states = [
        ("1. SUBMITTED:", "Student registers grievance. `worker_id` is NULL. Initial timestamp recorded."),
        ("2. WORKER ASSIGNED:", "Warden verifies grievance, selects maintenance worker, and assigns scheduled `visit_date`."),
        ("3. IN PROGRESS:", "Technician attends to repair on-site; work begins."),
        ("4. WORK COMPLETED:", "Warden inspects repairs, logs `work_completed_date` and `resolution_details`."),
        ("5. RESOLVED / REOPENED:", "Student verifies resolution and submits satisfaction feedback. If unsatisfied, student can reopen.")
    ]
    for lbl, txt in states:
        pl = tf_sm.add_paragraph()
        pl.text = f"\n• {lbl}"
        pl.font.size = Pt(9.5)
        pl.font.bold = True
        pl.font.color.rgb = C_TEXT_DARK
        pt = tf_sm.add_paragraph()
        pt.text = txt
        pt.font.size = Pt(8.5)
        pt.font.color.rgb = C_TEXT_MUTED

    add_notes(s17, """
Slide 17 covers security and our complaint state machine.
Security is paramount in database systems:
We never store plain text passwords in the database.
Using Werkzeug's `generate_password_hash` with PBKDF2-SHA256, passwords are salted and hashed before entering SQLite.
During login, `check_password_hash` verifies credentials without ever decrypting or exposing the actual password.
On the right, we see the complaint state machine:
It moves sequentially through 5 verifiable stages: Submitted, Worker Assigned, In Progress, Work Completed, and Resolved.
This structured lifecycle guarantees accountability at every stage of maintenance.
    """)

    print("Building Slide 18: UI Walkthrough: Student Portal...")
    # -------------------------------------------------------------
    # SLIDE 18: UI WALKTHROUGH: STUDENT PORTAL
    # -------------------------------------------------------------
    s18 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s18, C_PAGE_BG)
    add_header(s18, "User Interface Walkthrough", "Student Portal: Complaint Lodging & Tracking", "Intuitive, mobile-friendly interface designed for seamless grievance management")

    stu_cards = [
        ("Dynamic Student Registration", [
            "Students register with Name, Admission No, Phone, Semester, and Hostel.",
            "Hostels load dynamically from the `Hostel` database table.",
            "Direct Room Number entry automatically binds student to their room.",
            "Validates unique admission numbers and usernames."
        ], C_PURPLE_PRIMARY),
        ("Dashboard & KPI Overview", [
            "Clean lavender aesthetic featuring personalized student greeting.",
            "Instant summary statistic counters: Total, In Progress, and Resolved.",
            "Quick-action button to raise a new maintenance request.",
            "Direct profile view showing assigned room and hostel details."
        ], C_PURPLE_LIGHT),
        ("Complaint Submission Form", [
            "Dropdown of categories: Electrical, Plumbing, Cleaning, Internet, Furniture, Other.",
            "Selecting 'Other' dynamically reveals a custom category text input.",
            "Detailed description textarea capturing exact defect locations.",
            "Instant flash confirmation message upon submission."
        ], C_MINT),
        ("Real-Time Tracking & Feedback", [
            "Interactive tracking table displaying dates, assigned workers, and status.",
            "Color-coded status badges for instant readability.",
            "Feedback modal allowing students to confirm satisfactory repair.",
            "Option to reopen complaints if issues persist."
        ], C_AMBER)
    ]

    card_w = 5.7
    card_h = 2.4
    coords = [(0.8, 1.9), (6.8, 1.9), (0.8, 4.5), (6.8, 4.5)]
    for idx in range(4):
        title, pts, color = stu_cards[idx]
        x, y = coords[idx]
        c = add_card(s18, x, y, card_w, card_h)
        tf = c.text_frame
        tf.word_wrap = True
        pt = tf.paragraphs[0]
        pt.text = title
        pt.font.size = Pt(11.5)
        pt.font.bold = True
        pt.font.color.rgb = color
        for p in pts:
            pp = tf.add_paragraph()
            pp.text = f"• {p}"
            pp.font.size = Pt(8.5)
            pp.font.color.rgb = C_TEXT_MUTED

    add_notes(s18, """
Slide 18 demonstrates the Student Portal of HostelCare.
The UI adheres strictly to a modern lavender and purple palette.
Students can easily register by choosing their hostel from a dynamic database dropdown and entering their room number.
The student dashboard provides high-level metric cards showing their total complaints, in-progress tasks, and resolved issues.
When lodging a complaint, students pick categories like Electrical, Plumbing, or Internet; if they select 'Other', a dynamic text input appears.
Most importantly, students can track the exact status and provide closure feedback once repairs are executed.
    """)

    print("Building Slide 19: UI Walkthrough: Warden Portal...")
    # -------------------------------------------------------------
    # SLIDE 19: UI WALKTHROUGH: WARDEN PORTAL
    # -------------------------------------------------------------
    s19 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s19, C_PAGE_BG)
    add_header(s19, "User Interface Walkthrough", "Warden Portal: Operational Grievance Management", "Supervisory dashboard for worker assignment, scheduling, and completion auditing")

    war_cards = [
        ("Hostel-Specific Data Isolation", [
            "Wardens log in and see only complaints originating from their assigned hostel.",
            "Strict SQL `WHERE h.hostel_id = ?` prevents cross-hostel data leakage.",
            "Header prominently displays the warden's name and managed hostel facility."
        ], C_PURPLE_PRIMARY),
        ("Worker Assignment Modal", [
            "Wardens view submitted complaints and select qualified technicians.",
            "Workers dropdown is populated dynamically from the `Worker` table.",
            "Includes scheduled `visit_date` input for student preparation.",
            "Transitions status automatically to 'Worker Assigned'."
        ], C_PURPLE_LIGHT),
        ("Work Completion Audit", [
            "Warden marks repairs as complete upon on-site technician inspection.",
            "Records mandatory `work_completed_date` and `resolution_details`.",
            "Updates database state to 'Work Completed' for student verification."
        ], C_MINT),
        ("Complaint Filtering & Search", [
            "Instant filter tabs: All, Submitted, In Progress, Completed, Resolved.",
            "Real-time search bar filtering complaints by student name or room number.",
            "Direct visibility into student feedback and satisfaction ratings."
        ], C_AMBER)
    ]

    card_w = 5.7
    card_h = 2.4
    coords = [(0.8, 1.9), (6.8, 1.9), (0.8, 4.5), (6.8, 4.5)]
    for idx in range(4):
        title, pts, color = war_cards[idx]
        x, y = coords[idx]
        c = add_card(s19, x, y, card_w, card_h)
        tf = c.text_frame
        tf.word_wrap = True
        pt = tf.paragraphs[0]
        pt.text = title
        pt.font.size = Pt(11.5)
        pt.font.bold = True
        pt.font.color.rgb = color
        for p in pts:
            pp = tf.add_paragraph()
            pp.text = f"• {p}"
            pp.font.size = Pt(8.5)
            pp.font.color.rgb = C_TEXT_MUTED

    add_notes(s19, """
Slide 19 walks through the Warden Portal.
The warden plays the operational bridge between students and maintenance technicians.
Notice our data isolation design: wardens only see complaints from their own assigned hostel.
When a new complaint arrives, the warden opens an assignment modal, selects an available worker, sets a scheduled visit date, and submits the form.
Once the technician completes the repair, the warden logs the completion date and notes, triggering the student feedback loop.
Wardens can also filter complaints by status and search by student name or room number.
    """)

    print("Building Slide 20: UI Walkthrough: Admin Portal...")
    # -------------------------------------------------------------
    # SLIDE 20: UI WALKTHROUGH: ADMIN PORTAL
    # -------------------------------------------------------------
    s20 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s20, C_PAGE_BG)
    add_header(s20, "User Interface Walkthrough", "Admin Portal: Institutional Governance", "Centralized control for Hostels, Wardens, Maintenance Workers, and Categories")

    admin_cards = [
        ("Hostel Management Module", [
            "Create, edit, and inspect hostels across campus (Hostel Name, Location, Address, Type).",
            "Referential protection: Hostels cannot be deleted if active rooms or wardens exist.",
            "Responsive table view with direct edit modals."
        ], C_PURPLE_PRIMARY),
        ("Warden Management Module", [
            "Admin provisions warden accounts directly (Username, Password, Phone, Hostel).",
            "Public registration disabled for strict institutional security.",
            "Secure admin password reset utility for wardens."
        ], C_PURPLE_LIGHT),
        ("Worker Management Module", [
            "Add and update maintenance workers (Name, Phone Number, Address).",
            "Live workload tracker showing active complaints assigned to each worker.",
            "Deletion safeguard: Workers with active complaints cannot be removed."
        ], C_MINT),
        ("Category Governance Module", [
            "Manage valid complaint categories (Electrical, Plumbing, Cleaning, etc.).",
            "Enforces unique category names to prevent duplication.",
            "Safe deletion: Category can only be removed if not referenced by complaints."
        ], C_AMBER)
    ]

    card_w = 5.7
    card_h = 2.4
    coords = [(0.8, 1.9), (6.8, 1.9), (0.8, 4.5), (6.8, 4.5)]
    for idx in range(4):
        title, pts, color = admin_cards[idx]
        x, y = coords[idx]
        c = add_card(s20, x, y, card_w, card_h)
        tf = c.text_frame
        tf.word_wrap = True
        pt = tf.paragraphs[0]
        pt.text = title
        pt.font.size = Pt(11.5)
        pt.font.bold = True
        pt.font.color.rgb = color
        for p in pts:
            pp = tf.add_paragraph()
            pp.text = f"• {p}"
            pp.font.size = Pt(8.5)
            pp.font.color.rgb = C_TEXT_MUTED

    add_notes(s20, """
Slide 20 showcases the Admin Portal.
The Administrator oversees the entire system infrastructure:
1. Hostel Management: Admins can add or edit hostels. Crucially, a hostel cannot be deleted if rooms or wardens depend on it.
2. Warden Management: To maintain institutional security, public warden registration is completely disabled. Only the admin can provision warden credentials and assign hostels.
3. Worker Management: Admins manage maintenance workers and monitor active task counts.
4. Category Governance: Admins maintain complaint categories with duplicate prevention and safe deletion guardrails.
    """)

    print("Building Slide 21: Testing & Validation...")
    # -------------------------------------------------------------
    # SLIDE 21: TESTING & VALIDATION
    # -------------------------------------------------------------
    s21 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s21, C_PAGE_BG)
    add_header(s21, "Quality Assurance", "Testing, Verification & Constraint Enforcement", "Systematic test cases validating database constraints, security, and edge-case handling")

    # Table of Test Cases
    c_table = add_card(s21, 0.8, 1.9, 11.733, 4.9)
    tf_t = c_table.text_frame
    tf_t.word_wrap = True
    pt = tf_t.paragraphs[0]
    pt.text = "FORMAL DATABASE TEST MATRIX & VERIFICATION RESULTS"
    pt.font.size = Pt(11)
    pt.font.bold = True
    pt.font.color.rgb = C_PURPLE_PRIMARY

    test_cases = [
        ("TC-01", "Unique Constraint Enforcement", "Register student with an existing `admission_no` or `username`", "Database raises IntegrityError; app flashes friendly duplicate warning", "PASSED ✔"),
        ("TC-02", "Foreign Key Integrity Check", "Attempt to delete a Worker with active complaints assigned", "Query check detects active foreign key references and rejects deletion", "PASSED ✔"),
        ("TC-03", "Composite Key Uniqueness", "Insert Room '101' twice under the same `hostel_id`", "SQLite enforces `UNIQUE(hostel_id, room_no)`; duplicate rejected", "PASSED ✔"),
        ("TC-04", "SQL Injection Resistance", "Inject `' OR '1'='1` into login username and search query fields", "Parameterized SQL treats input as literal string; injection completely neutralized", "PASSED ✔"),
        ("TC-05", "ACID Rollback Verification", "Simulate database interruption during work completion update", "Transaction catches `sqlite3.Error`, executes `connection.rollback()`", "PASSED ✔"),
        ("TC-06", "Role-Based Access Control", "Access `/admin/dashboard` as unauthenticated or student user", "Session decorator redirects immediately to login with unauthorized flash", "PASSED ✔")
    ]

    for tc_id, name, test_desc, expected, status in test_cases:
        p1 = tf_t.add_paragraph()
        p1.text = f"\n[{tc_id}] {name}  ──  {status}"
        p1.font.size = Pt(9.5)
        p1.font.bold = True
        p1.font.color.rgb = C_TEXT_DARK
        p2 = tf_t.add_paragraph()
        p2.text = f"    Action: {test_desc}  ➔  Outcome: {expected}"
        p2.font.size = Pt(8.5)
        p2.font.color.rgb = C_TEXT_MUTED

    add_notes(s21, """
Slide 21 presents our systematic Testing and Validation Matrix.
We rigorously tested all database constraints and operational edge cases:
- TC-01 verified that duplicate admission numbers or usernames are rejected.
- TC-02 tested foreign key deletion guardrails: deleting a worker with assigned complaints is prevented with a clear user alert.
- TC-03 verified composite uniqueness on room numbers.
- TC-04 confirmed that parameterized SQL queries prevent SQL injection payloads like ' OR '1'='1.
- TC-05 tested ACID rollback by simulating database errors during complaint completion.
- TC-06 confirmed that role-based access decorators block unauthorized portal traversal.
All test cases passed with 100% compliance.
    """)

    print("Building Slide 22: Team Roles & Contributions...")
    # -------------------------------------------------------------
    # SLIDE 22: TEAM ROLES & CONTRIBUTIONS
    # -------------------------------------------------------------
    s22 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s22, C_PAGE_BG)
    add_header(s22, "Project Execution", "Team Roles & Individual Contributions", "Equal collaboration across conceptual modeling, database implementation, backend, and UI")

    team = [
        ("Nivedya Ganesan", "Conceptual Modeling & Normalization Lead", [
            "Led Entity-Relationship (ER) modeling and attribute classification.",
            "Conducted formal 1NF, 2NF, 3NF, and BCNF normalization proofs.",
            "Designed relational schema mappings and key constraints.",
            "Prepared technical documentation and database report."
        ], C_PURPLE_PRIMARY),
        ("Fathima Hiba", "Database Implementation & SQL Query Specialist", [
            "Authored `schema.sql` and database creation DDL scripts.",
            "Implemented multi-table INNER and LEFT JOIN relational queries.",
            "Formulated analytical aggregate queries (`COUNT`, `GROUP BY`).",
            "Configured `PRAGMA foreign_keys = ON` and integrity test suite."
        ], C_PURPLE_LIGHT),
        ("Anakha N.C.", "Backend Integration & Security Engineer", [
            "Developed Python-Flask backend routes and connection lifecycles.",
            "Implemented Werkzeug cryptographic password hashing.",
            "Architected ACID transaction management (`commit`/`rollback`).",
            "Configured cloud deployment on Render and Git version control."
        ], C_MINT),
        ("Anjana P.K.", "Frontend Architecture & UI/UX Designer", [
            "Designed the responsive Lavender/Purple UI design system.",
            "Built interactive Jinja2 templates for Student, Warden, and Admin.",
            "Engineered dynamic category selectors and complaint state tracking.",
            "Conducted end-to-end integration and usability verification."
        ], C_AMBER)
    ]

    card_w = 2.7
    card_h = 4.9
    for idx, (name, role, tasks, color) in enumerate(team):
        x = 0.8 + idx * 3.0
        c = add_card(s22, x, 1.9, card_w, card_h)
        tf = c.text_frame
        tf.word_wrap = True
        pn = tf.paragraphs[0]
        pn.text = name
        pn.font.size = Pt(13)
        pn.font.bold = True
        pn.font.color.rgb = color

        pr = tf.add_paragraph()
        pr.text = role
        pr.font.size = Pt(9.5)
        pr.font.bold = True
        pr.font.color.rgb = C_TEXT_DARK

        for t in tasks:
            pt = tf.add_paragraph()
            pt.text = f"\n▪ {t}"
            pt.font.size = Pt(8.5)
            pt.font.color.rgb = C_TEXT_MUTED

    add_notes(s22, """
Slide 22 outlines our individual team roles and collaborative contributions.
Our team functioned as a cohesive engineering unit:
- Nivedya led conceptual modeling, ER design, and the formal normalization proofs up to BCNF.
- Fathima authored our SQL DDL and developed the complex JOIN queries and aggregations.
- Anakha engineered the Python Flask backend, session security, password hashing, and ACID transaction blocks.
- Anjana crafted the lavender and purple UI design system, Jinja templates, dynamic state tracking, and end-to-end usability testing.
Every member contributed substantially to the success of this project.
    """)

    print("Building Slide 23: Limitations & Future Enhancements...")
    # -------------------------------------------------------------
    # SLIDE 23: LIMITATIONS & FUTURE ENHANCEMENTS
    # -------------------------------------------------------------
    s23 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s23, C_PAGE_BG)
    add_header(s23, "Critical Reflection", "System Limitations & Future Enhancements", "Acknowledging technical boundaries and outlining the roadmap for enterprise expansion")

    # Left: Limitations
    c_lim = add_card(s23, 0.8, 1.9, 5.7, 4.9, bg_color=RGBColor(255, 252, 252), border_color=RGBColor(254, 202, 202))
    tf_l = c_lim.text_frame
    tf_l.word_wrap = True
    p_lt = tf_l.paragraphs[0]
    p_lt.text = "CURRENT SYSTEM LIMITATIONS"
    p_lt.font.size = Pt(11)
    p_lt.font.bold = True
    p_lt.font.color.rgb = C_ROSE

    limits = [
        ("SQLite Concurrency Threshold:", "SQLite locks the database file during writes. While ideal for a single college campus, an enterprise university system with thousands of simultaneous concurrent writes would benefit from client-server database engines."),
        ("No Automated SMS/Email Gateway:", "Status updates currently require students and wardens to log into the web portal; direct SMS or WhatsApp API triggers are not yet integrated."),
        ("No Photo Attachment Support:", "Complaints are currently text-based. Capturing photo attachments of damaged fixtures in blob storage would provide additional visual context.")
    ]
    for lbl, txt in limits:
        pl = tf_l.add_paragraph()
        pl.text = f"\n▪ {lbl}"
        pl.font.size = Pt(9.5)
        pl.font.bold = True
        pl.font.color.rgb = RGBColor(185, 28, 28)
        pt = tf_l.add_paragraph()
        pt.text = txt
        pt.font.size = Pt(8.5)
        pt.font.color.rgb = C_TEXT_MUTED

    # Right: Future Enhancements
    c_fut = add_card(s23, 6.8, 1.9, 5.7, 4.9, bg_color=RGBColor(250, 255, 252), border_color=RGBColor(167, 243, 208))
    tf_fu = c_fut.text_frame
    tf_fu.word_wrap = True
    p_fut = tf_fu.paragraphs[0]
    p_fut.text = "FUTURE ENHANCEMENT ROADMAP"
    p_fut.font.size = Pt(11)
    p_fut.font.bold = True
    p_fut.font.color.rgb = C_MINT

    futs = [
        ("PostgreSQL Database Migration:", "Seamless migration from SQLite to PostgreSQL utilizing connection pooling for high-concurrency multi-campus university deployments."),
        ("Automated WhatsApp / Email Alerts:", "Integration with Twilio / SendGrid APIs to dispatch instant SMS or WhatsApp notifications when worker visit dates are assigned."),
        ("Mobile Progressive Web App (PWA):", "Offline-first PWA with push notifications and mobile camera photo capture for damaged equipment."),
        ("AI-Powered Smart Categorization:", "Natural Language Processing (NLP) to parse complaint descriptions and automatically recommend severity and appropriate technician.")
    ]
    for lbl, txt in futs:
        pl = tf_fu.add_paragraph()
        pl.text = f"\n✔ {lbl}"
        pl.font.size = Pt(9.5)
        pl.font.bold = True
        pl.font.color.rgb = RGBColor(4, 120, 87)
        pt = tf_fu.add_paragraph()
        pt.text = txt
        pt.font.size = Pt(8.5)
        pt.font.color.rgb = C_TEXT_MUTED

    add_notes(s23, """
Slide 23 offers an honest engineering evaluation of our project's limitations and future roadmap.
Currently, SQLite provides file-level database locking, which works flawlessly for a single college campus but could encounter bottlenecks under massive multi-college concurrency.
Furthermore, notifications currently rely on portal logins, and complaints are text-based.
In the future, we plan to migrate the database tier to PostgreSQL, integrate WhatsApp and SMS notifications via Twilio, add photo upload capabilities for broken fixtures, and leverage NLP algorithms to automatically prioritize critical emergencies like electrical hazards.
    """)

    print("Building Slide 24: Conclusion & Q&A...")
    # -------------------------------------------------------------
    # SLIDE 24: CONCLUSION & Q&A
    # -------------------------------------------------------------
    s24 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s24, C_DARK_BG)

    # Top Title
    tb_end = s24.shapes.add_textbox(Inches(0.8), Inches(0.8), Inches(11.733), Inches(1.5))
    tf_end = tb_end.text_frame
    tf_end.word_wrap = True
    pe1 = tf_end.paragraphs[0]
    pe1.text = "CONCLUSION & PROJECT SUMMARY"
    pe1.font.size = Pt(28)
    pe1.font.bold = True
    pe1.font.color.rgb = RGBColor(255, 255, 255)

    pe2 = tf_end.add_paragraph()
    pe2.text = "HostelCare demonstrates the transformative power of Relational DBMS in campus administration."
    pe2.font.size = Pt(14)
    pe2.font.color.rgb = RGBColor(196, 181, 253)

    # Summary Card
    c_sum = add_card(s24, 0.8, 2.4, 6.5, 4.3, bg_color=RGBColor(45, 34, 82), border_color=RGBColor(124, 93, 240))
    tf_su = c_sum.text_frame
    tf_su.word_wrap = True
    psu = tf_su.paragraphs[0]
    psu.text = "KEY ACCOMPLISHMENTS"
    psu.font.size = Pt(12)
    psu.font.bold = True
    psu.font.color.rgb = RGBColor(196, 181, 253)

    achievements = [
        "Eliminated manual paper register inefficiencies with a robust 6-table relational schema.",
        "Guaranteed 3NF/BCNF normalization with complete freedom from data anomalies.",
        "Enforced strict integrity constraints: composite unique keys, foreign keys, and domain checks.",
        "Demonstrated practical ACID transactions with atomic rollback and commit routines.",
        "Successfully deployed live online on Render with public GitHub repository."
    ]
    for a in achievements:
        pa = tf_su.add_paragraph()
        pa.text = f"\n✔ {a}"
        pa.font.size = Pt(10.5)
        pa.font.color.rgb = RGBColor(240, 235, 255)

    # Q&A / Links Card
    c_qa = add_card(s24, 7.6, 2.4, 4.9, 4.3, bg_color=RGBColor(45, 34, 82), border_color=RGBColor(124, 93, 240))
    tf_qa = c_qa.text_frame
    tf_qa.word_wrap = True
    pqa = tf_qa.paragraphs[0]
    pqa.text = "THANK YOU & Q / A"
    pqa.font.size = Pt(14)
    pqa.font.bold = True
    pqa.font.color.rgb = RGBColor(255, 255, 255)
    pqa.alignment = PP_ALIGN.CENTER

    p_subqa = tf_qa.add_paragraph()
    p_subqa.text = "We welcome questions and feedback from Professor Reema and the evaluation panel.\n"
    p_subqa.font.size = Pt(11)
    p_subqa.font.color.rgb = RGBColor(196, 181, 253)
    p_subqa.alignment = PP_ALIGN.CENTER

    links = [
        ("Live Website:", "https://hostelcare-73ot.onrender.com/"),
        ("GitHub Repo:", "https://github.com/ahmadmaqboolpktl-web/Hostelcare.git"),
        ("Department:", "Information Technology"),
        ("Institution:", "LBS College of Engineering, Kasaragod")
    ]
    for lbl, val in links:
        plk = tf_qa.add_paragraph()
        plk.text = f"{lbl} {val}"
        plk.font.size = Pt(9.5)
        plk.font.color.rgb = RGBColor(240, 235, 255)

    add_notes(s24, """
In conclusion, HostelCare demonstrates how core DBMS theory directly solves real-world campus problems.
By combining conceptual ER modeling, rigorous normalization, SQLite relational storage, and Flask web integration, we created a production-ready application that brings transparency, accountability, and efficiency to hostel living.
Our live web app is hosted on Render, and our complete source code is open on GitHub.
We sincerely thank our guide, Professor Reema, and the Department of Information Technology for their guidance.
We are now happy to answer any questions. Thank you!
    """)

    # Output file paths
    local_output_path = r"c:\Hostelcare\HostelCare_DBMS_Mini_Project.pptx"
    prs.save(local_output_path)
    print(f"Presentation saved successfully to: {local_output_path}")

    return local_output_path

if __name__ == "__main__":
    create_deck()

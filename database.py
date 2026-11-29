
import sqlite3
import hashlib
import secrets


def init_db():
    conn = sqlite3.connect("rpms.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            objectives TEXT NOT NULL,
            research_area TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            progress INTEGER DEFAULT 0,
            researcher_id INTEGER
        )
    """)

    # Add researcher_id to existing databases if missing
    cursor.execute("PRAGMA table_info(projects)")
    columns = [column[1] for column in cursor.fetchall()]

    if "researcher_id" not in columns:
        cursor.execute("""
            ALTER TABLE projects
            ADD COLUMN researcher_id INTEGER
        """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS proposals (
            proposal_id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            researcher_id TEXT NOT NULL,
            proposal_details TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            feedback TEXT DEFAULT 'Not reviewed yet'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS milestones (
            milestone_id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            milestone_title TEXT NOT NULL,
            description TEXT NOT NULL,
            deadline TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            progress INTEGER DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            document_id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            document_title TEXT NOT NULL,
            file_name TEXT NOT NULL,
            file_path TEXT NOT NULL,
            feedback TEXT DEFAULT 'No feedback yet'
        )
    """)

    # Check whether document_title already exists
    cursor.execute("PRAGMA table_info(documents)")
    columns = [column[1] for column in cursor.fetchall()]

    if "document_title" not in columns:
        cursor.execute("""
            ALTER TABLE documents
            ADD COLUMN document_title TEXT DEFAULT ''
        """)

    conn.commit()
    conn.close()


def add_project(title, description, objectives, research_area, researcher_id=None):
    conn = sqlite3.connect("rpms.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO projects
        (title, description, objectives, research_area, researcher_id)
        VALUES (?, ?, ?, ?, ?)
    """, (title, description, objectives, research_area, researcher_id))

    conn.commit()
    conn.close()


def get_projects(researcher_id=None):
    conn = sqlite3.connect("rpms.db")
    cursor = conn.cursor()

    if researcher_id is not None:
        cursor.execute("""
            SELECT * FROM projects
            WHERE researcher_id = ?
        """, (researcher_id,))
    else:
        cursor.execute("SELECT * FROM projects")

    rows = cursor.fetchall()
    columns = [column[0] for column in cursor.description]

    projects = [
        dict(zip(columns, row))
        for row in rows
    ]

    conn.close()
    return projects


def update_project(project_id, title, description, objectives, research_area):
    conn = sqlite3.connect("rpms.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE projects
        SET title = ?,
            description = ?,
            objectives = ?,
            research_area = ?
        WHERE id = ?
    """, (title, description, objectives, research_area, project_id))

    conn.commit()
    conn.close()


def add_proposal(project_id, researcher_id, proposal_details):
    conn = sqlite3.connect("rpms.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO proposals
        (project_id, researcher_id, proposal_details)
        VALUES (?, ?, ?)
    """, (project_id, researcher_id, proposal_details))

    conn.commit()
    conn.close()



def get_proposals(researcher_id=None):
    conn = sqlite3.connect("rpms.db")
    cursor = conn.cursor()

    if researcher_id is not None:
        cursor.execute("""
            SELECT
                proposals.proposal_id,
                proposals.project_id,
                projects.title,
                proposals.researcher_id,
                proposals.proposal_details,
                proposals.status,
                proposals.feedback
            FROM proposals
            JOIN projects
            ON proposals.project_id = projects.id
            WHERE proposals.researcher_id = ?
        """, (researcher_id,))

    else:
        cursor.execute("""
            SELECT
                proposals.proposal_id,
                proposals.project_id,
                projects.title,
                proposals.researcher_id,
                proposals.proposal_details,
                proposals.status,
                proposals.feedback
            FROM proposals
            JOIN projects
            ON proposals.project_id = projects.id
        """)

    rows = cursor.fetchall()
    columns = [column[0] for column in cursor.description]

    proposals = [
        dict(zip(columns, row))
        for row in rows
    ]

    conn.close()
    return proposals


def review_proposal(proposal_id, status, feedback):
    conn = sqlite3.connect("rpms.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE proposals
        SET status = ?, feedback = ?
        WHERE proposal_id = ?
    """, (status, feedback, proposal_id))

    conn.commit()
    conn.close()


def add_milestone(project_id, milestone_title, description, deadline):
    conn = sqlite3.connect("rpms.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO milestones
        (project_id, milestone_title, description, deadline)
        VALUES (?, ?, ?, ?)
    """, (project_id, milestone_title, description, deadline))

    conn.commit()
    conn.close()


def get_milestones(researcher_id=None):
    conn = sqlite3.connect("rpms.db")
    cursor = conn.cursor()

    if researcher_id is not None:
        cursor.execute("""
            SELECT
                milestones.milestone_id,
                milestones.project_id,
                projects.title,
                milestones.milestone_title,
                milestones.description,
                milestones.deadline,
                milestones.status,
                milestones.progress
            FROM milestones
            JOIN projects
            ON milestones.project_id = projects.id
            WHERE projects.researcher_id = ?
        """, (researcher_id,))

    else:
        cursor.execute("""
            SELECT
                milestones.milestone_id,
                milestones.project_id,
                projects.title,
                milestones.milestone_title,
                milestones.description,
                milestones.deadline,
                milestones.status,
                milestones.progress
            FROM milestones
            JOIN projects
            ON milestones.project_id = projects.id
        """)

    rows = cursor.fetchall()
    columns = [column[0] for column in cursor.description]

    milestones = [
        dict(zip(columns, row))
        for row in rows
    ]

    conn.close()
    return milestones

def update_milestone(milestone_id, status, progress):
    conn = sqlite3.connect("rpms.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE milestones
        SET status = ?, progress = ?
        WHERE milestone_id = ?
    """, (status, progress, milestone_id))

    conn.commit()
    conn.close()


def add_document(project_id, document_title, file_name, file_path):
    conn = sqlite3.connect("rpms.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO documents
        (project_id, document_title, file_name, file_path)
        VALUES (?, ?, ?, ?)
    """, (project_id, document_title, file_name, file_path))

    conn.commit()
    conn.close()



def get_documents(researcher_id=None):
    conn = sqlite3.connect("rpms.db")
    cursor = conn.cursor()

    if researcher_id is not None:
        cursor.execute("""
            SELECT
                documents.document_id,
                documents.project_id,
                projects.title AS project_title,
                documents.document_title,
                documents.file_name,
                documents.file_path,
                documents.feedback
            FROM documents
            JOIN projects
            ON documents.project_id = projects.id
            WHERE projects.researcher_id = ?
        """, (researcher_id,))

    else:
        cursor.execute("""
            SELECT
                documents.document_id,
                documents.project_id,
                projects.title AS project_title,
                documents.document_title,
                documents.file_name,
                documents.file_path,
                documents.feedback
            FROM documents
            JOIN projects
            ON documents.project_id = projects.id
        """)

    rows = cursor.fetchall()
    columns = [column[0] for column in cursor.description]

    documents = [
        dict(zip(columns, row))
        for row in rows
    ]

    conn.close()
    return documents


def update_document_feedback(document_id, feedback):
    conn = sqlite3.connect("rpms.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE documents
        SET feedback = ?
        WHERE document_id = ?
    """, (feedback, document_id))

    conn.commit()
    conn.close()


# Authentication functions

def hash_password(password):
    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    )

    return salt + ":" + password_hash.hex()


def verify_password(password, stored_password):
    salt, saved_hash = stored_password.split(":")

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    )

    return secrets.compare_digest(
        password_hash.hex(),
        saved_hash
    )


def register_user(name, email, password, role):
    conn = sqlite3.connect("rpms.db")
    cursor = conn.cursor()

    hashed_password = hash_password(password)

    try:
        cursor.execute("""
            INSERT INTO users (name, email, password, role)
            VALUES (?, ?, ?, ?)
        """, (name, email, hashed_password, role))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def login_user(email, password):
    conn = sqlite3.connect("rpms.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT user_id, name, email, password, role
        FROM users
        WHERE email = ?
    """, (email,))

    user = cursor.fetchone()
    conn.close()

    if user and verify_password(password, user[3]):
        return {
            "user_id": user[0],
            "name": user[1],
            "email": user[2],
            "role": user[4]
        }

    return None


def create_demo_accounts():

    demo_accounts = [
        (
            "Demo Supervisor",
            "supervisor@rpms.com",
            "super1234@@",
            "Supervisor"
        ),
        (
            "Demo Administrator",
            "admin@rpms.com",
            "admin1234@",
            "Administrator"
        )
    ]

    conn = sqlite3.connect("rpms.db")
    cursor = conn.cursor()

    for name, email, password, role in demo_accounts:

        hashed_password = hash_password(password)

        cursor.execute("""
            UPDATE users
            SET password = ?, role = ?, name = ?
            WHERE email = ?
        """, (hashed_password, role, name, email))

        if cursor.rowcount == 0:
            cursor.execute("""
                INSERT INTO users (name, email, password, role)
                VALUES (?, ?, ?, ?)
            """, (name, email, hashed_password, role))

    conn.commit()
    conn.close()


init_db()
create_demo_accounts()

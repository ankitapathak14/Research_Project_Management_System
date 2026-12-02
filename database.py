import sqlite3
import hashlib
import secrets


DB_PATH = "rpms.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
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

    # Add missing columns to existing projects table safely
    cursor.execute("PRAGMA table_info(projects)")
    project_columns = [column[1] for column in cursor.fetchall()]

    if "researcher_id" not in project_columns:
        cursor.execute("""
            ALTER TABLE projects
            ADD COLUMN researcher_id INTEGER
        """)

    if "supervisor_id" not in project_columns:
        cursor.execute("""
            ALTER TABLE projects
            ADD COLUMN supervisor_id INTEGER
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
    doc_columns = [column[1] for column in cursor.fetchall()]

    if "document_title" not in doc_columns:
        cursor.execute("""
            ALTER TABLE documents
            ADD COLUMN document_title TEXT DEFAULT ''
        """)

    conn.commit()
    conn.close()


def get_supervisors():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT user_id, name, email
        FROM users
        WHERE role = 'Supervisor'
        ORDER BY name ASC
    """)

    rows = cursor.fetchall()
    columns = [column[0] for column in cursor.description]
    conn.close()

    return [dict(zip(columns, row)) for row in rows]


def get_users_map():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT user_id, name FROM users")
    rows = cursor.fetchall()
    conn.close()

    return {row[0]: row[1] for row in rows}


def add_project(title, description, objectives, research_area, researcher_id=None, supervisor_id=None):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO projects
        (title, description, objectives, research_area, researcher_id, supervisor_id)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (title, description, objectives, research_area, researcher_id, supervisor_id))

    conn.commit()
    conn.close()


def get_projects(researcher_id=None, supervisor_id=None):
    conn = get_connection()
    cursor = conn.cursor()

    if researcher_id is not None:
        cursor.execute("""
            SELECT * FROM projects
            WHERE researcher_id = ?
            ORDER BY id DESC
        """, (researcher_id,))
    elif supervisor_id is not None:
        cursor.execute("""
            SELECT * FROM projects
            WHERE supervisor_id = ? OR supervisor_id IS NULL
            ORDER BY id DESC
        """, (supervisor_id,))
    else:
        cursor.execute("SELECT * FROM projects ORDER BY id DESC")

    rows = cursor.fetchall()
    columns = [column[0] for column in cursor.description]

    projects = [
        dict(zip(columns, row))
        for row in rows
    ]

    conn.close()
    return projects


def update_project(project_id, title, description, objectives, research_area, status=None, progress=None, supervisor_id=None):
    conn = get_connection()
    cursor = conn.cursor()

    if status is not None and progress is not None:
        cursor.execute("""
            UPDATE projects
            SET title = ?,
                description = ?,
                objectives = ?,
                research_area = ?,
                status = ?,
                progress = ?,
                supervisor_id = ?
            WHERE id = ?
        """, (title, description, objectives, research_area, status, int(progress), supervisor_id, project_id))
    else:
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


def update_project_status(project_id, status, progress):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE projects
        SET status = ?, progress = ?
        WHERE id = ?
    """, (status, int(progress), project_id))

    conn.commit()
    conn.close()


def delete_project(project_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM proposals WHERE project_id = ?", (project_id,))
    cursor.execute("DELETE FROM milestones WHERE project_id = ?", (project_id,))
    cursor.execute("DELETE FROM documents WHERE project_id = ?", (project_id,))
    cursor.execute("DELETE FROM projects WHERE id = ?", (project_id,))

    conn.commit()
    conn.close()


def sync_project_progress(project_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT status, progress
        FROM milestones
        WHERE project_id = ?
    """, (project_id,))
    rows = cursor.fetchall()

    if rows:
        avg_progress = round(sum(int(row[1]) for row in rows) / len(rows))
        statuses = [row[0] for row in rows]

        if all(status == "Completed" for status in statuses) or avg_progress == 100:
            project_status = "Completed"
        elif any(status in ("In Progress", "Completed") for status in statuses) or avg_progress > 0:
            project_status = "In Progress"
        else:
            project_status = "Pending"

        cursor.execute("""
            UPDATE projects
            SET progress = ?, status = ?
            WHERE id = ?
        """, (avg_progress, project_status, project_id))
        conn.commit()

    conn.close()


def add_proposal(project_id, researcher_id, proposal_details):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO proposals
        (project_id, researcher_id, proposal_details)
        VALUES (?, ?, ?)
    """, (project_id, researcher_id, proposal_details))

    conn.commit()
    conn.close()


def get_proposals(researcher_id=None, supervisor_id=None):
    conn = get_connection()
    cursor = conn.cursor()

    base_query = """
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
    """

    if researcher_id is not None:
        cursor.execute(
            base_query + " WHERE proposals.researcher_id = ? ORDER BY proposals.proposal_id DESC",
            (str(researcher_id),)
        )
    elif supervisor_id is not None:
        cursor.execute(
            base_query + " WHERE (projects.supervisor_id = ? OR projects.supervisor_id IS NULL) ORDER BY proposals.proposal_id DESC",
            (supervisor_id,)
        )
    else:
        cursor.execute(base_query + " ORDER BY proposals.proposal_id DESC")

    rows = cursor.fetchall()
    columns = [column[0] for column in cursor.description]

    proposals = [
        dict(zip(columns, row))
        for row in rows
    ]

    conn.close()
    return proposals


def review_proposal(proposal_id, status, feedback):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE proposals
        SET status = ?, feedback = ?
        WHERE proposal_id = ?
    """, (status, feedback, proposal_id))

    conn.commit()
    conn.close()


def add_milestone(project_id, milestone_title, description, deadline):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO milestones
        (project_id, milestone_title, description, deadline)
        VALUES (?, ?, ?, ?)
    """, (project_id, milestone_title, description, deadline))

    conn.commit()
    conn.close()
    sync_project_progress(project_id)


def get_milestones(researcher_id=None, supervisor_id=None):
    conn = get_connection()
    cursor = conn.cursor()

    base_query = """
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
    """

    if researcher_id is not None:
        cursor.execute(
            base_query + " WHERE projects.researcher_id = ? ORDER BY milestones.milestone_id DESC",
            (researcher_id,)
        )
    elif supervisor_id is not None:
        cursor.execute(
            base_query + " WHERE (projects.supervisor_id = ? OR projects.supervisor_id IS NULL) ORDER BY milestones.milestone_id DESC",
            (supervisor_id,)
        )
    else:
        cursor.execute(base_query + " ORDER BY milestones.milestone_id DESC")

    rows = cursor.fetchall()
    columns = [column[0] for column in cursor.description]

    milestones = [
        dict(zip(columns, row))
        for row in rows
    ]

    conn.close()
    return milestones


def update_milestone(milestone_id, status, progress):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT project_id FROM milestones WHERE milestone_id = ?", (milestone_id,))
    row = cursor.fetchone()

    cursor.execute("""
        UPDATE milestones
        SET status = ?, progress = ?
        WHERE milestone_id = ?
    """, (status, int(progress), milestone_id))

    conn.commit()
    conn.close()

    if row:
        sync_project_progress(row[0])


def delete_milestone(milestone_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT project_id FROM milestones WHERE milestone_id = ?", (milestone_id,))
    row = cursor.fetchone()

    cursor.execute("DELETE FROM milestones WHERE milestone_id = ?", (milestone_id,))
    conn.commit()
    conn.close()

    if row:
        sync_project_progress(row[0])


def add_document(project_id, document_title, file_name, file_path):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO documents
        (project_id, document_title, file_name, file_path)
        VALUES (?, ?, ?, ?)
    """, (project_id, document_title, file_name, file_path))

    conn.commit()
    conn.close()


def get_documents(researcher_id=None, supervisor_id=None):
    conn = get_connection()
    cursor = conn.cursor()

    base_query = """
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
    """

    if researcher_id is not None:
        cursor.execute(
            base_query + " WHERE projects.researcher_id = ? ORDER BY documents.document_id DESC",
            (researcher_id,)
        )
    elif supervisor_id is not None:
        cursor.execute(
            base_query + " WHERE (projects.supervisor_id = ? OR projects.supervisor_id IS NULL) ORDER BY documents.document_id DESC",
            (supervisor_id,)
        )
    else:
        cursor.execute(base_query + " ORDER BY documents.document_id DESC")

    rows = cursor.fetchall()
    columns = [column[0] for column in cursor.description]

    documents = [
        dict(zip(columns, row))
        for row in rows
    ]

    conn.close()
    return documents


def update_document_feedback(document_id, feedback):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE documents
        SET feedback = ?
        WHERE document_id = ?
    """, (feedback, document_id))

    conn.commit()
    conn.close()


def get_project_reports(researcher_id=None, supervisor_id=None):
    """Build aggregated per-project report data directly from SQLite tables."""
    projects = get_projects(researcher_id=researcher_id, supervisor_id=supervisor_id)
    proposals = get_proposals(researcher_id=researcher_id, supervisor_id=supervisor_id)
    milestones = get_milestones(researcher_id=researcher_id, supervisor_id=supervisor_id)
    documents = get_documents(researcher_id=researcher_id, supervisor_id=supervisor_id)
    users_map = get_users_map()

    report_rows = []
    for project in projects:
        pid = project["id"]
        proj_proposals = [p for p in proposals if p["project_id"] == pid]
        proj_milestones = [m for m in milestones if m["project_id"] == pid]
        proj_documents = [d for d in documents if d["project_id"] == pid]

        completed_ms = sum(1 for m in proj_milestones if m["status"] == "Completed")
        latest_proposal_status = proj_proposals[0]["status"] if proj_proposals else "None"
        reviewed_docs = sum(1 for d in proj_documents if d["feedback"] != "No feedback yet")

        researcher_name = users_map.get(project.get("researcher_id"), "Unassigned")
        supervisor_name = users_map.get(project.get("supervisor_id"), "All / Unassigned")

        report_rows.append({
            "Project ID": pid,
            "Project Title": project["title"],
            "Research Area": project["research_area"],
            "Researcher": researcher_name,
            "Supervisor": supervisor_name,
            "Project Status": project["status"],
            "Progress (%)": int(project["progress"]),
            "Proposal Status": latest_proposal_status,
            "Proposals": len(proj_proposals),
            "Milestones Completed": f"{completed_ms}/{len(proj_milestones)}",
            "Documents Reviewed": f"{reviewed_docs}/{len(proj_documents)}",
        })

    return report_rows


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
    conn = get_connection()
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
    conn = get_connection()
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

    conn = get_connection()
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

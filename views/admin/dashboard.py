import html
import sqlite3
import streamlit as st

from database import get_projects


def show_dashboard():

    user = st.session_state["user"]

    projects = get_projects()

    # Get registered users
    conn = sqlite3.connect("rpms.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM users
        WHERE role = 'Researcher'
    """)
    total_researchers = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM users
        WHERE role = 'Supervisor'
    """)
    total_supervisors = cursor.fetchone()[0]

    conn.close()

    # Project statistics
    total_projects = len(projects)

    ongoing_projects = sum(
        1 for project in projects
        if project["status"] == "In Progress"
    )

    completed_projects = sum(
        1 for project in projects
        if project["status"] == "Completed"
    )

    pending_projects = sum(
        1 for project in projects
        if project["status"] == "Pending"
    )

    # Welcome section
    st.markdown(
        f"""
        <div class="page-header">
            <p class="section-label">ADMINISTRATOR OVERVIEW</p>
            <h1>Welcome, {html.escape(user["name"])}!</h1>
            <p class="page-subtitle">
                Monitor users and oversee the research management system.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # User summary cards
    st.markdown(
        """
        <p class="section-heading">User Overview</p>
        <p class="section-sub">Registered accounts across academic roles.</p>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3, gap="medium")

    metrics = [
        ("👥", "Total Users", total_users),
        ("🔬", "Researchers", total_researchers),
        ("🎓", "Supervisors", total_supervisors)
    ]

    for column, (icon, label, value) in zip([col1, col2, col3], metrics):
        column.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-header">
                    <span class="metric-label">{label}</span>
                    <span class="metric-icon">{icon}</span>
                </div>
                <div class="metric-value">{value}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")

    # Project summary
    st.markdown(
        """
        <p class="section-heading">Project Overview</p>
        <p class="section-sub">System-wide status of all research projects.</p>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4, gap="medium")

    project_metrics = [
        ("📁", "Total Projects", total_projects),
        ("🔬", "Ongoing", ongoing_projects),
        ("📝", "Pending", pending_projects),
        ("✅", "Completed", completed_projects)
    ]

    for column, (icon, label, value) in zip([col1, col2, col3, col4], project_metrics):
        column.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-header">
                    <span class="metric-label">{label}</span>
                    <span class="metric-icon">{icon}</span>
                </div>
                <div class="metric-value">{value}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")

    # Recent projects
    st.markdown(
        """
        <p class="section-heading">Recent Research Projects</p>
        <p class="section-sub">Directory of submitted research projects.</p>
        """,
        unsafe_allow_html=True
    )

    if projects:

        project_data = [
            {
                "Project ID": project["id"],
                "Project Name": project["title"],
                "Research Area": project["research_area"],
                "Status": project["status"],
                "Progress": f'{project["progress"]}%'
            }
            for project in projects
        ]

        st.dataframe(
            project_data,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No research projects have been added yet.")

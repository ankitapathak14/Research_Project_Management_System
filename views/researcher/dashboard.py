import html
import streamlit as st
from database import get_projects, get_proposals


def _status_badge_class(status):
    if status == "Completed":
        return "status-completed"
    if status == "In Progress":
        return "status-progress"
    return "status-pending"


def show_dashboard():

    user = st.session_state["user"]

    projects = get_projects(researcher_id=user["user_id"])
    proposals = get_proposals(researcher_id=str(user["user_id"]))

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
            <p class="section-label">RESEARCHER OVERVIEW</p>
            <h1>Welcome, {html.escape(user["name"])}!</h1>
            <p class="page-subtitle">
                Here's an overview of your research activities.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Summary cards
    col1, col2, col3, col4 = st.columns(4, gap="medium")

    metrics = [
        ("📁", "Total Projects", total_projects),
        ("🔬", "Active Projects", ongoing_projects),
        ("📝", "Pending Projects", pending_projects),
        ("✅", "Completed Projects", completed_projects)
    ]

    for column, (icon, label, value) in zip([col1, col2, col3, col4], metrics):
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

    # Project progress & status breakdown
    left, right = st.columns([1.45, 1], gap="large")

    with left:

        st.markdown(
            """
            <p class="section-heading">My Project Progress</p>
            <p class="section-sub">Track the progress of your research projects.</p>
            """,
            unsafe_allow_html=True
        )

        if projects:

            for project in projects:

                progress = max(0, min(100, int(project["progress"])))
                badge_class = _status_badge_class(project["status"])

                st.markdown(
                    f"""
                    <div class="project-card">
                        <div class="project-card-header">
                            <p class="project-title">{html.escape(project["title"])}</p>
                            <span class="status-badge {badge_class}">{html.escape(project["status"])}</span>
                        </div>
                        <p class="project-description">{html.escape(project["research_area"])}</p>
                        <div class="progress-meta">
                            <span>Completion</span>
                            <span>{progress}%</span>
                        </div>
                        <div class="progress-track">
                            <div class="progress-fill" style="width:{progress}%;"></div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        else:
            st.info("You haven't created any projects yet.")

    with right:

        st.markdown(
            """
            <p class="section-heading">Project Status</p>
            <p class="section-sub">Current status of your research projects.</p>
            """,
            unsafe_allow_html=True
        )

        status_cards = [
            ("In Progress", ongoing_projects, "status-progress", "Projects currently active"),
            ("Completed", completed_projects, "status-completed", "Projects completed"),
            ("Pending", pending_projects, "status-pending", "Projects awaiting progress")
        ]

        for label, value, badge_class, description in status_cards:

            st.markdown(
                f"""
                <div class="status-summary-card">
                    <div>
                        <span class="status-badge {badge_class}">{label}</span>
                        <p class="status-summary-desc">{description}</p>
                    </div>
                    <div class="status-summary-count">{value}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    # Proposal status & supervisor feedback
    st.markdown(
        """
        <p class="section-heading">Proposal Status & Supervisor Feedback</p>
        <p class="section-sub">Latest approval outcomes and feedback from your supervisor.</p>
        """,
        unsafe_allow_html=True
    )

    if proposals:
        proposal_table = [
            {
                "Proposal ID": p["proposal_id"],
                "Project": p["title"],
                "Status": p["status"],
                "Supervisor Feedback": p["feedback"]
            }
            for p in proposals
        ]
        st.dataframe(proposal_table, width="stretch", hide_index=True)
    else:
        st.info("You haven't submitted any proposals yet.")

    # Recent projects table
    st.markdown(
        """
        <p class="section-heading">My Recent Research Projects</p>
        <p class="section-sub">A quick view of your recently added projects.</p>
        """,
        unsafe_allow_html=True
    )

    table_data = [
        {
            "Project Name": project["title"],
            "Research Area": project["research_area"],
            "Status": project["status"],
            "Progress": f'{project["progress"]}%'
        }
        for project in projects
    ]

    if table_data:

        st.dataframe(
            table_data,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("You haven't added any projects yet.")

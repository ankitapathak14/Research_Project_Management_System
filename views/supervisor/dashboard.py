import html
import streamlit as st

from database import (
    get_projects,
    get_proposals,
    get_milestones,
    get_documents
)


def _status_badge_class(status):
    if status == "Completed":
        return "status-completed"
    if status == "In Progress":
        return "status-progress"
    return "status-pending"


def show_dashboard():

    user = st.session_state["user"]

    projects = get_projects()
    proposals = get_proposals()
    milestones = get_milestones()
    documents = get_documents()

    pending_proposals = sum(
        1 for proposal in proposals
        if proposal["status"] == "Pending"
    )

    pending_feedback = sum(
        1 for document in documents
        if document["feedback"] == "No feedback yet"
    )

    ongoing_projects = sum(
        1 for project in projects
        if project["status"] == "In Progress"
    )

    completed_projects = sum(
        1 for project in projects
        if project["status"] == "Completed"
    )

    st.markdown(
        f"""
        <div class="page-header">
            <p class="section-label">SUPERVISOR OVERVIEW</p>
            <h1>Welcome, {html.escape(user["name"])}!</h1>
            <p class="page-subtitle">
                Monitor research projects and review researcher submissions.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Summary cards
    col1, col2, col3, col4 = st.columns(4, gap="medium")

    metrics = [
        ("📁", "Total Projects", len(projects)),
        ("📝", "Pending Proposals", pending_proposals),
        ("📄", "Pending Feedback", pending_feedback),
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

    st.write("")

    left, right = st.columns([1.45, 1], gap="large")

    with left:

        st.markdown(
            """
            <p class="section-heading">Project Overview</p>
            <p class="section-sub">Current research project progress.</p>
            """,
            unsafe_allow_html=True
        )

        if projects:

            for project in projects[:3]:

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
            st.info("No research projects available.")

    with right:

        st.markdown(
            """
            <p class="section-heading">Project Status</p>
            <p class="section-sub">Overall project and review summary.</p>
            """,
            unsafe_allow_html=True
        )

        status_cards = [
            ("Ongoing Projects", ongoing_projects, "status-progress", "Projects currently in progress"),
            ("Completed Projects", completed_projects, "status-completed", "Projects marked completed"),
            ("Pending Proposals", pending_proposals, "status-pending", "Proposals awaiting supervisor review")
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

    st.write("")

    # Pending proposals
    st.markdown(
        """
        <p class="section-heading">Proposal Reviews</p>
        <p class="section-sub">Proposals awaiting supervisor review.</p>
        """,
        unsafe_allow_html=True
    )

    pending_list = [
        proposal for proposal in proposals
        if proposal["status"] == "Pending"
    ]

    if pending_list:

        proposal_data = [
            {
                "Project": proposal["title"],
                "Researcher ID": proposal["researcher_id"],
                "Status": proposal["status"]
            }
            for proposal in pending_list
        ]

        st.dataframe(
            proposal_data,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("There are no pending proposals.")

    st.write("")

    # Recent milestones
    st.markdown(
        """
        <p class="section-heading">Recent Milestones</p>
        <p class="section-sub">Latest project milestones and deadlines.</p>
        """,
        unsafe_allow_html=True
    )

    if milestones:

        milestone_data = [
            {
                "Project": milestone["title"],
                "Milestone": milestone["milestone_title"],
                "Deadline": milestone["deadline"],
                "Status": milestone["status"],
                "Progress": f'{milestone["progress"]}%'
            }
            for milestone in milestones[:5]
        ]

        st.dataframe(
            milestone_data,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No milestones have been added yet.")

import html
import streamlit as st

from database import (
    get_projects,
    add_proposal,
    get_proposals,
    review_proposal
)


def show_proposal_review():

    user = st.session_state["user"]
    role = user["role"]
    user_id = str(user["user_id"])

    flash_msg = st.session_state.pop("prop_flash_success", None)

    st.markdown(
        """
        <div class="page-header">
            <p class="section-label">PROPOSALS</p>
            <h1>Proposal Review</h1>
            <p class="page-subtitle">Submit research proposals and manage supervisor reviews.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if flash_msg:
        st.success(flash_msg)

    # RESEARCHER VIEW

    if role == "Researcher":

        projects = get_projects(researcher_id=user["user_id"])
        proposals = get_proposals(researcher_id=user_id)

        st.markdown(
            """
            <p class="section-heading">My Submitted Proposals</p>
            <p class="section-sub">Track review statuses and supervisor feedback.</p>
            """,
            unsafe_allow_html=True
        )

    # SUPERVISOR VIEW

    elif role == "Supervisor":

        all_proposals = get_proposals(supervisor_id=user["user_id"])

        col_head, col_filter = st.columns([2, 1], gap="medium")
        with col_head:
            st.markdown(
                """
                <p class="section-heading">Review Submitted Proposals</p>
                <p class="section-sub">Evaluate researcher proposals and record review decisions.</p>
                """,
                unsafe_allow_html=True
            )
        with col_filter:
            status_filter = st.selectbox(
                "Filter by Status",
                ["All", "Pending", "Approved", "Rejected"],
                label_visibility="collapsed"
            )

        if status_filter == "All":
            proposals = all_proposals
        else:
            proposals = [p for p in all_proposals if p["status"] == status_filter]

    # ADMINISTRATOR VIEW

    elif role == "Administrator":

        proposals = get_proposals()

        st.markdown(
            """
            <p class="section-heading">All Submitted Proposals</p>
            <p class="section-sub">View submitted proposals and review outcomes.</p>
            """,
            unsafe_allow_html=True
        )

    else:
        st.error("You do not have permission to access this page.")
        return

    # DISPLAY PROPOSALS

    if proposals:

        st.dataframe(
            proposals,
            column_config={
                "proposal_id": "Proposal ID",
                "project_id": "Project ID",
                "title": "Project Title",
                "researcher_id": "Researcher ID",
                "proposal_details": "Proposal Details",
                "status": "Status",
                "feedback": "Supervisor Feedback"
            },
            hide_index=True,
            width="stretch"
        )

    else:
        st.info("No proposals match the current view.")

    # RESEARCHER: PROPOSAL FEEDBACK INSPECTOR & SUBMIT PROPOSAL

    if role == "Researcher":

        if proposals:
            st.markdown(
                """
                <p class="section-heading">Proposal Status & Feedback Details</p>
                <p class="section-sub">Select a submitted proposal to read the complete supervisor feedback.</p>
                """,
                unsafe_allow_html=True
            )

            with st.container(border=True):
                proposal_ids = [p["proposal_id"] for p in proposals]
                selected_pid = st.selectbox(
                    "Select Proposal to Inspect",
                    proposal_ids,
                    format_func=lambda pid: next(
                        f'{p["title"]} — {p["status"]} (Proposal #{p["proposal_id"]})'
                        for p in proposals
                        if p["proposal_id"] == pid
                    )
                )
                sel = next(p for p in proposals if p["proposal_id"] == selected_pid)

                col_d1, col_d2 = st.columns(2, gap="large")
                with col_d1:
                    st.markdown(
                        f"""
                        <div class="detail-box">
                            <div class="detail-box-label">Proposal Details</div>
                            {html.escape(sel["proposal_details"])}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                with col_d2:
                    st.markdown(
                        f"""
                        <div class="detail-box">
                            <div class="detail-box-label">Status: {html.escape(sel["status"])} · Supervisor Feedback</div>
                            {html.escape(sel["feedback"])}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        st.markdown(
            """
            <p class="section-heading">Submit a New Proposal</p>
            <p class="section-sub">Attach a proposal summary to one of your research projects.</p>
            """,
            unsafe_allow_html=True
        )

        if projects:

            with st.form("proposal_form"):

                project_options = {
                    f'{project["title"]} (ID: {project["id"]})': project["id"]
                    for project in projects
                }

                col1, col2 = st.columns([1, 1.7], gap="large")

                with col1:
                    selected_project = st.selectbox(
                        "Select Research Project",
                        list(project_options.keys())
                    )

                with col2:
                    proposal_details = st.text_area(
                        "Proposal Details",
                        height=150
                    )

                submitted = st.form_submit_button("Submit Proposal")

                if submitted:

                    if proposal_details.strip() == "":
                        st.error("Please enter the proposal details.")

                    else:
                        project_id = project_options[selected_project]

                        add_proposal(
                            project_id,
                            user_id,
                            proposal_details.strip()
                        )

                        st.session_state["prop_flash_success"] = "Proposal submitted successfully!"
                        st.rerun()

        else:
            st.info("Please create a research project before submitting a proposal.")

    # ONLY SUPERVISORS CAN REVIEW PROPOSALS

    if role == "Supervisor" and proposals:

        st.markdown(
            """
            <p class="section-heading">Review a Proposal</p>
            <p class="section-sub">Inspect proposal details and submit your decision.</p>
            """,
            unsafe_allow_html=True
        )

        with st.container(border=True):

            col_left, col_right = st.columns([1, 1.25], gap="large")

            with col_left:

                proposal_ids = [
                    proposal["proposal_id"]
                    for proposal in proposals
                ]

                selected_proposal_id = st.selectbox(
                    "Select Proposal",
                    proposal_ids,
                    format_func=lambda proposal_id: next(
                        f'{proposal["title"]} - Researcher {proposal["researcher_id"]} (#{proposal["proposal_id"]})'
                        for proposal in proposals
                        if proposal["proposal_id"] == proposal_id
                    )
                )

                selected_proposal = next(
                    proposal
                    for proposal in proposals
                    if proposal["proposal_id"] == selected_proposal_id
                )

                st.markdown(
                    f"""
                    <div class="detail-box">
                        <div class="detail-box-label">Proposal Details</div>
                        {html.escape(selected_proposal["proposal_details"])}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with col_right:

                status_choices = ["Pending", "Approved", "Rejected"]
                cur_status = selected_proposal["status"]
                if cur_status not in status_choices:
                    cur_status = "Pending"

                with st.form("review_form", border=False):

                    review_status = st.selectbox(
                        "Update Proposal Status",
                        status_choices,
                        index=status_choices.index(cur_status)
                    )

                    supervisor_feedback = st.text_area(
                        "Supervisor Feedback",
                        value=(
                            "" if selected_proposal["feedback"] == "Not reviewed yet"
                            else selected_proposal["feedback"]
                        ),
                        height=120
                    )

                    review_submitted = st.form_submit_button("Save Review", width="stretch")

                    if review_submitted:

                        if (
                            review_status == "Rejected"
                            and supervisor_feedback.strip() == ""
                        ):
                            st.error("Please provide feedback for rejected proposals.")

                        else:
                            review_proposal(
                                selected_proposal_id,
                                review_status,
                                supervisor_feedback.strip()
                                or "No additional feedback"
                            )

                            st.session_state["prop_flash_success"] = "Proposal review saved successfully!"
                            st.rerun()

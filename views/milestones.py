import streamlit as st

from database import (
    get_projects,
    add_milestone,
    get_milestones,
    update_milestone
)


def show_milestones():

    user = st.session_state["user"]
    role = user["role"]

    st.markdown(
        """
        <div class="page-header">
            <p class="section-label">MILESTONES</p>
            <h1>Milestones and Progress</h1>
            <p class="page-subtitle">Track project milestones and deadlines.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # RESEARCHER VIEW

    if role == "Researcher":

        researcher_id = user["user_id"]
        projects = get_projects(researcher_id)
        milestones = get_milestones(researcher_id)

        st.markdown(
            """
            <p class="section-heading">My Project Milestones</p>
            <p class="section-sub">Monitor deadlines and completion across your projects.</p>
            """,
            unsafe_allow_html=True
        )

    # SUPERVISOR VIEW

    elif role == "Supervisor":

        milestones = get_milestones()

        st.markdown(
            """
            <p class="section-heading">All Project Milestones</p>
            <p class="section-sub">Monitor milestone deadlines and project progress.</p>
            """,
            unsafe_allow_html=True
        )

    # ADMINISTRATOR VIEW

    elif role == "Administrator":

        milestones = get_milestones()

        st.markdown(
            """
            <p class="section-heading">All Project Milestones</p>
            <p class="section-sub">View milestone information across all research projects.</p>
            """,
            unsafe_allow_html=True
        )

    else:
        st.error("You do not have permission to access this page.")
        return

    # DISPLAY MILESTONES

    if milestones:

        st.dataframe(
            milestones,
            column_config={
                "milestone_id": "Milestone ID",
                "project_id": "Project ID",
                "title": "Project Title",
                "milestone_title": "Milestone Title",
                "description": "Description",
                "deadline": "Deadline",
                "status": "Status",
                "progress": "Progress (%)"
            },
            hide_index=True,
            width="stretch"
        )

    else:
        st.info("No milestones have been added yet.")

    # RESEARCHER ADD & UPDATE MILESTONES

    if role == "Researcher":

        st.write("")

        if projects and milestones:

            col_add, col_update = st.columns(2, gap="large")

            with col_add:
                st.markdown(
                    """
                    <p class="section-heading">Add a New Milestone</p>
                    <p class="section-sub">Define a new deliverable and target deadline.</p>
                    """,
                    unsafe_allow_html=True
                )

                project_options = {
                    project["title"]: project["id"]
                    for project in projects
                }

                with st.form("milestone_form"):

                    col_p, col_d = st.columns(2, gap="medium")

                    with col_p:
                        selected_project = st.selectbox(
                            "Select Research Project",
                            list(project_options.keys())
                        )

                    with col_d:
                        deadline = st.date_input("Milestone Deadline")

                    milestone_title = st.text_input("Milestone Title")
                    description = st.text_area("Milestone Description")

                    submitted = st.form_submit_button("Add Milestone", width="stretch")

                    if submitted:

                        if (
                            milestone_title.strip() == ""
                            or description.strip() == ""
                        ):
                            st.error("Please fill in all the required fields.")

                        else:
                            project_id = project_options[selected_project]

                            add_milestone(
                                project_id,
                                milestone_title,
                                description,
                                deadline.strftime("%Y-%m-%d")
                            )

                            st.success("Milestone added successfully!")
                            st.rerun()

            with col_update:
                st.markdown(
                    """
                    <p class="section-heading">Update Milestone Progress</p>
                    <p class="section-sub">Adjust status and completion percentage.</p>
                    """,
                    unsafe_allow_html=True
                )

                with st.container(border=True):

                    milestone_options = {
                        f'{milestone["milestone_title"]} (ID: {milestone["milestone_id"]})':
                        milestone["milestone_id"]
                        for milestone in milestones
                    }

                    selected_milestone = st.selectbox(
                        "Select Milestone",
                        list(milestone_options.keys())
                    )

                    selected_milestone_id = milestone_options[selected_milestone]

                    milestone_data = next(
                        milestone
                        for milestone in milestones
                        if milestone["milestone_id"] == selected_milestone_id
                    )

                    status_options = ["Pending", "In Progress", "Completed"]

                    current_status = milestone_data["status"]

                    if current_status not in status_options:
                        current_status = "Pending"

                    status = st.selectbox(
                        "Milestone Status",
                        status_options,
                        index=status_options.index(current_status)
                    )

                    progress = st.slider(
                        "Progress (%)",
                        min_value=0,
                        max_value=100,
                        value=int(milestone_data["progress"])
                    )

                    if st.button("Update Milestone", width="stretch"):

                        update_milestone(
                            selected_milestone_id,
                            status,
                            progress
                        )

                        st.success("Milestone updated successfully!")
                        st.rerun()

        elif projects:
            st.markdown(
                """
                <p class="section-heading">Add a New Milestone</p>
                <p class="section-sub">Define a new deliverable and target deadline.</p>
                """,
                unsafe_allow_html=True
            )

            project_options = {
                project["title"]: project["id"]
                for project in projects
            }

            with st.form("milestone_form"):

                col1, col2 = st.columns(2, gap="medium")

                with col1:
                    selected_project = st.selectbox(
                        "Select Research Project",
                        list(project_options.keys())
                    )
                    milestone_title = st.text_input("Milestone Title")

                with col2:
                    deadline = st.date_input("Milestone Deadline")
                    description = st.text_area("Milestone Description")

                submitted = st.form_submit_button("Add Milestone")

                if submitted:

                    if (
                        milestone_title.strip() == ""
                        or description.strip() == ""
                    ):
                        st.error("Please fill in all the required fields.")

                    else:
                        project_id = project_options[selected_project]

                        add_milestone(
                            project_id,
                            milestone_title,
                            description,
                            deadline.strftime("%Y-%m-%d")
                        )

                        st.success("Milestone added successfully!")
                        st.rerun()

        else:
            st.info("Please create a research project before adding milestones.")

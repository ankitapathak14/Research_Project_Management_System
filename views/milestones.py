import streamlit as st

from database import (
    get_projects,
    add_milestone,
    get_milestones,
    update_milestone,
    delete_milestone
)


def show_milestones():

    user = st.session_state["user"]
    role = user["role"]

    flash_msg = st.session_state.pop("ms_flash_success", None)

    st.markdown(
        """
        <div class="page-header">
            <p class="section-label">MILESTONES</p>
            <h1>Milestones and Progress</h1>
            <p class="page-subtitle">Track project milestones, deadlines, and completion progress.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if flash_msg:
        st.success(flash_msg)

    # ROLE DATA LOADING

    if role == "Researcher":

        researcher_id = user["user_id"]
        projects = get_projects(researcher_id=researcher_id)
        milestones = get_milestones(researcher_id=researcher_id)

        st.markdown(
            """
            <p class="section-heading">My Project Milestones</p>
            <p class="section-sub">Monitor deadlines and update completion progress across your projects.</p>
            """,
            unsafe_allow_html=True
        )

    elif role == "Supervisor":

        projects = []
        milestones = get_milestones(supervisor_id=user["user_id"])

        st.markdown(
            """
            <p class="section-heading">Project Milestones (Read-Only)</p>
            <p class="section-sub">View milestone deadlines, status, and completion progress for assigned projects.</p>
            """,
            unsafe_allow_html=True
        )

    elif role == "Administrator":

        projects = []
        milestones = get_milestones()

        st.markdown(
            """
            <p class="section-heading">All Project Milestones (Read-Only)</p>
            <p class="section-sub">View milestone information across all research projects.</p>
            """,
            unsafe_allow_html=True
        )

    else:
        st.error("You do not have permission to access this page.")
        return

    # DISPLAY MILESTONES (WITH PROGRESS BAR COLUMN)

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
                "progress": st.column_config.ProgressColumn(
                    "Progress (%)",
                    min_value=0,
                    max_value=100,
                    format="%d%%"
                )
            },
            hide_index=True,
            width="stretch"
        )

    else:
        st.info("No milestones have been added yet.")

    # ONLY RESEARCHERS CAN CREATE, UPDATE, OR DELETE MILESTONES

    if role == "Researcher":

        if projects and milestones:

            col_add, col_update = st.columns(2, gap="large")

            with col_add:
                st.markdown(
                    """
                    <p class="section-heading">Add a New Milestone</p>
                    <p class="section-sub">Define a deliverable and target deadline.</p>
                    """,
                    unsafe_allow_html=True
                )

                project_options = {
                    f'{project["title"]} (ID: {project["id"]})': project["id"]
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
                                milestone_title.strip(),
                                description.strip(),
                                deadline.strftime("%Y-%m-%d")
                            )

                            st.session_state["ms_flash_success"] = "Milestone added successfully!"
                            st.rerun()

            with col_update:
                st.markdown(
                    """
                    <p class="section-heading">Update Milestone Progress</p>
                    <p class="section-sub">Adjust status and completion percentage (syncs project progress).</p>
                    """,
                    unsafe_allow_html=True
                )

                with st.container(border=True):

                    milestone_options = {
                        f'{milestone["milestone_title"]} — {milestone["title"]} (ID: {milestone["milestone_id"]})':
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
                        index=status_options.index(current_status),
                        key=f"ms_status_{selected_milestone_id}"
                    )

                    progress = st.slider(
                        "Progress (%)",
                        min_value=0,
                        max_value=100,
                        value=int(milestone_data["progress"]),
                        key=f"ms_progress_{selected_milestone_id}"
                    )

                    if st.button("Update Milestone", width="stretch"):

                        update_milestone(
                            selected_milestone_id,
                            status,
                            progress
                        )

                        st.session_state["ms_flash_success"] = "Milestone updated successfully!"
                        st.rerun()

                    with st.expander("Delete Selected Milestone"):
                        confirm_ms_del = st.checkbox(
                            f'Confirm deletion of "{milestone_data["milestone_title"]}" (ID: {selected_milestone_id})',
                            key=f"confirm_del_ms_{selected_milestone_id}"
                        )
                        if st.button("Delete Milestone", key=f"btn_del_ms_{selected_milestone_id}", width="stretch"):
                            if confirm_ms_del:
                                delete_milestone(selected_milestone_id)
                                st.session_state["ms_flash_success"] = "Milestone deleted successfully!"
                                st.rerun()
                            else:
                                st.error("Please confirm deletion first.")

        elif projects:
            st.markdown(
                """
                <p class="section-heading">Add a New Milestone</p>
                <p class="section-sub">Define a deliverable and target deadline.</p>
                """,
                unsafe_allow_html=True
            )

            project_options = {
                f'{project["title"]} (ID: {project["id"]})': project["id"]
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
                            milestone_title.strip(),
                            description.strip(),
                            deadline.strftime("%Y-%m-%d")
                        )

                        st.session_state["ms_flash_success"] = "Milestone added successfully!"
                        st.rerun()

        else:
            st.info("Please create a research project before adding milestones.")

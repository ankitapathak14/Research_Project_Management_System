import streamlit as st

from database import (
    add_project,
    get_projects,
    update_project,
    update_project_status,
    delete_project,
    get_supervisors,
    get_users_map
)


def show_research_projects():

    user = st.session_state["user"]
    role = user["role"]

    flash_msg = st.session_state.pop("proj_flash_success", None)

    st.markdown(
        """
        <div class="page-header">
            <p class="section-label">PROJECTS</p>
            <h1>Research Projects</h1>
            <p class="page-subtitle">View and manage research projects.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if flash_msg:
        st.success(flash_msg)

    supervisors = get_supervisors()
    users_map = get_users_map()

    # Build supervisor selector mapping (None = Any / Unassigned)
    supervisor_options = {"Unassigned / Any Supervisor": None}
    for sup in supervisors:
        supervisor_options[f'{sup["name"]} ({sup["email"]})'] = sup["user_id"]

    # ROLE DATA LOADING

    if role == "Researcher":

        researcher_id = user["user_id"]
        projects = get_projects(researcher_id=researcher_id)

        st.markdown(
            """
            <p class="section-heading">My Research Projects</p>
            <p class="section-sub">Overview of all research projects you have created.</p>
            """,
            unsafe_allow_html=True
        )

    elif role == "Supervisor":

        projects = get_projects(supervisor_id=user["user_id"])

        st.markdown(
            """
            <p class="section-heading">Assigned Research Projects</p>
            <p class="section-sub">Monitor assigned and open research projects and update their status.</p>
            """,
            unsafe_allow_html=True
        )

    elif role == "Administrator":

        projects = get_projects()

        st.markdown(
            """
            <p class="section-heading">All Research Projects</p>
            <p class="section-sub">Directory of research projects across the system.</p>
            """,
            unsafe_allow_html=True
        )

    else:
        st.error("You do not have permission to access this page.")
        return

    # DISPLAY PROJECTS

    if projects:

        display_rows = [
            {
                "Project ID": p["id"],
                "Project Title": p["title"],
                "Research Area": p["research_area"],
                "Researcher": users_map.get(p.get("researcher_id"), "Unassigned"),
                "Supervisor": users_map.get(p.get("supervisor_id"), "Any / Unassigned"),
                "Status": p["status"],
                "Progress (%)": int(p["progress"]),
                "Description": p["description"],
                "Objectives": p["objectives"]
            }
            for p in projects
        ]

        st.dataframe(
            display_rows,
            hide_index=True,
            width="stretch"
        )

    else:
        st.info("No research projects are available.")

    # RESEARCHER CREATE, EDIT & DELETE WORKSPACE

    if role == "Researcher":

        if projects:
            col_add, col_edit = st.columns(2, gap="large")

            with col_add:
                st.markdown(
                    """
                    <p class="section-heading">Add a New Project</p>
                    <p class="section-sub">Register a new research project.</p>
                    """,
                    unsafe_allow_html=True
                )

                with st.form("project_form"):

                    title = st.text_input("Project Title")

                    research_area = st.selectbox(
                        "Research Area",
                        [
                            "Artificial Intelligence",
                            "Data Science",
                            "Cybersecurity",
                            "Internet of Things",
                            "Other"
                        ]
                    )

                    selected_sup_label = st.selectbox(
                        "Assign Supervisor",
                        list(supervisor_options.keys())
                    )

                    description = st.text_area("Project Description")
                    objectives = st.text_area("Project Objectives")

                    submitted = st.form_submit_button("Add Project", width="stretch")

                    if submitted:

                        if (
                            title.strip() == ""
                            or description.strip() == ""
                            or objectives.strip() == ""
                        ):
                            st.error("Please fill in all the project details.")

                        else:
                            add_project(
                                title.strip(),
                                description.strip(),
                                objectives.strip(),
                                research_area,
                                researcher_id,
                                supervisor_options[selected_sup_label]
                            )

                            st.session_state["proj_flash_success"] = "Project added successfully!"
                            st.rerun()

            with col_edit:
                st.markdown(
                    """
                    <p class="section-heading">Edit or Delete Project</p>
                    <p class="section-sub">Update details or remove an existing project.</p>
                    """,
                    unsafe_allow_html=True
                )

                with st.container(border=True):

                    project_ids = [project["id"] for project in projects]

                    selected_id = st.selectbox(
                        "Select a project to manage",
                        project_ids,
                        format_func=lambda project_id: next(
                            f'{project["title"]} (ID: {project["id"]})'
                            for project in projects
                            if project["id"] == project_id
                        )
                    )

                    selected_project = next(
                        project
                        for project in projects
                        if project["id"] == selected_id
                    )

                    areas = [
                        "Artificial Intelligence",
                        "Data Science",
                        "Cybersecurity",
                        "Internet of Things",
                        "Other"
                    ]

                    if selected_project["research_area"] not in areas:
                        areas.append(selected_project["research_area"])

                    sup_labels = list(supervisor_options.keys())
                    current_sup_id = selected_project.get("supervisor_id")
                    current_sup_index = 0
                    for idx, lbl in enumerate(sup_labels):
                        if supervisor_options[lbl] == current_sup_id:
                            current_sup_index = idx
                            break

                    status_options = ["Pending", "In Progress", "Completed"]
                    current_status = selected_project["status"]
                    if current_status not in status_options:
                        current_status = "Pending"

                    with st.form("edit_project_form", border=False):

                        edited_title = st.text_input(
                            "Project Title",
                            value=selected_project["title"]
                        )

                        col_a, col_b = st.columns(2, gap="medium")
                        with col_a:
                            edited_area = st.selectbox(
                                "Research Area",
                                areas,
                                index=areas.index(selected_project["research_area"])
                            )
                        with col_b:
                            edited_sup_label = st.selectbox(
                                "Assigned Supervisor",
                                sup_labels,
                                index=current_sup_index
                            )

                        col_s, col_p = st.columns(2, gap="medium")
                        with col_s:
                            edited_status = st.selectbox(
                                "Project Status",
                                status_options,
                                index=status_options.index(current_status)
                            )
                        with col_p:
                            edited_progress = st.slider(
                                "Progress (%)",
                                min_value=0,
                                max_value=100,
                                value=int(selected_project["progress"])
                            )

                        edited_description = st.text_area(
                            "Project Description",
                            value=selected_project["description"]
                        )

                        edited_objectives = st.text_area(
                            "Project Objectives",
                            value=selected_project["objectives"]
                        )

                        update_button = st.form_submit_button("Update Project", width="stretch")

                        if update_button:

                            if (
                                edited_title.strip() == ""
                                or edited_description.strip() == ""
                                or edited_objectives.strip() == ""
                            ):
                                st.error("Please fill in all the project details.")

                            else:
                                update_project(
                                    selected_id,
                                    edited_title.strip(),
                                    edited_description.strip(),
                                    edited_objectives.strip(),
                                    edited_area,
                                    edited_status,
                                    edited_progress,
                                    supervisor_options[edited_sup_label]
                                )

                                st.session_state["proj_flash_success"] = "Project updated successfully!"
                                st.rerun()

                    with st.expander("Delete Selected Project"):
                        st.warning(
                            "Deleting this project will also remove its associated proposals, milestones, and document records."
                        )
                        confirm_delete = st.checkbox(
                            f'Confirm deletion of "{selected_project["title"]}" (ID: {selected_id})',
                            key=f"confirm_del_proj_{selected_id}"
                        )
                        if st.button("Delete Project", key=f"btn_del_proj_{selected_id}", width="stretch"):
                            if confirm_delete:
                                delete_project(selected_id)
                                st.session_state["proj_flash_success"] = "Project deleted successfully!"
                                st.rerun()
                            else:
                                st.error("Please check the confirmation box before deleting.")

        else:
            st.markdown(
                """
                <p class="section-heading">Add a New Project</p>
                <p class="section-sub">Register your first research project to get started.</p>
                """,
                unsafe_allow_html=True
            )

            with st.form("project_form"):

                col1, col2, col3 = st.columns(3, gap="medium")

                with col1:
                    title = st.text_input("Project Title")
                with col2:
                    research_area = st.selectbox(
                        "Research Area",
                        [
                            "Artificial Intelligence",
                            "Data Science",
                            "Cybersecurity",
                            "Internet of Things",
                            "Other"
                        ]
                    )
                with col3:
                    selected_sup_label = st.selectbox(
                        "Assign Supervisor",
                        list(supervisor_options.keys())
                    )

                col_d, col_o = st.columns(2, gap="medium")

                with col_d:
                    description = st.text_area("Project Description")
                with col_o:
                    objectives = st.text_area("Project Objectives")

                submitted = st.form_submit_button("Add Project")

                if submitted:

                    if (
                        title.strip() == ""
                        or description.strip() == ""
                        or objectives.strip() == ""
                    ):
                        st.error("Please fill in all the project details.")

                    else:
                        add_project(
                            title.strip(),
                            description.strip(),
                            objectives.strip(),
                            research_area,
                            researcher_id,
                            supervisor_options[selected_sup_label]
                        )

                        st.session_state["proj_flash_success"] = "Project added successfully!"
                        st.rerun()

    # SUPERVISOR STATUS MANAGEMENT

    elif role == "Supervisor" and projects:

        st.markdown(
            """
            <p class="section-heading">Update Project Status</p>
            <p class="section-sub">Track or adjust overall status and progress for an assigned project.</p>
            """,
            unsafe_allow_html=True
        )

        with st.container(border=True):

            col_left, col_right = st.columns([1, 1.3], gap="large")

            with col_left:
                project_ids = [p["id"] for p in projects]
                selected_id = st.selectbox(
                    "Select Project",
                    project_ids,
                    format_func=lambda pid: next(
                        f'{p["title"]} (ID: {p["id"]})'
                        for p in projects
                        if p["id"] == pid
                    )
                )
                selected_project = next(p for p in projects if p["id"] == selected_id)
                st.caption(
                    f'Researcher: {users_map.get(selected_project.get("researcher_id"), "Unassigned")} · '
                    f'Area: {selected_project["research_area"]}'
                )

            with col_right:
                status_options = ["Pending", "In Progress", "Completed"]
                current_status = selected_project["status"]
                if current_status not in status_options:
                    current_status = "Pending"

                new_status = st.selectbox(
                    "Project Status",
                    status_options,
                    index=status_options.index(current_status),
                    key=f"sup_proj_status_{selected_id}"
                )
                new_progress = st.slider(
                    "Overall Progress (%)",
                    min_value=0,
                    max_value=100,
                    value=int(selected_project["progress"]),
                    key=f"sup_proj_prog_{selected_id}"
                )

                if st.button("Save Project Status", width="stretch"):
                    update_project_status(selected_id, new_status, new_progress)
                    st.session_state["proj_flash_success"] = "Project status updated successfully!"
                    st.rerun()

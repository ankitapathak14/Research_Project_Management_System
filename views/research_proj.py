import streamlit as st

from database import (
    add_project,
    get_projects,
    update_project
)


def show_research_projects():

    user = st.session_state["user"]
    role = user["role"]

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

    # RESEARCHER VIEW

    if role == "Researcher":

        researcher_id = user["user_id"]
        projects = get_projects(researcher_id)

        st.markdown(
            """
            <p class="section-heading">My Research Projects</p>
            <p class="section-sub">Overview of all research projects you have created.</p>
            """,
            unsafe_allow_html=True
        )

    # SUPERVISOR AND ADMINISTRATOR VIEW

    elif role in ["Supervisor", "Administrator"]:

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

        st.dataframe(
            projects,
            column_config={
                "id": "Project ID",
                "title": "Project Title",
                "description": "Description",
                "objectives": "Objectives",
                "research_area": "Research Area",
                "status": "Status",
                "progress": "Progress (%)",
                "researcher_id": None
            },
            hide_index=True,
            width="stretch"
        )

    else:
        st.info("No research projects are available.")

    # RESEARCHER CREATE & EDIT WORKSPACE

    if role == "Researcher":

        st.write("")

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
                                title,
                                description,
                                objectives,
                                research_area,
                                researcher_id
                            )

                            st.success("Project added successfully!")
                            st.rerun()

            with col_edit:
                st.markdown(
                    """
                    <p class="section-heading">Edit Project Details</p>
                    <p class="section-sub">Update information for an existing project.</p>
                    """,
                    unsafe_allow_html=True
                )

                with st.container(border=True):

                    project_ids = [project["id"] for project in projects]

                    selected_id = st.selectbox(
                        "Select a project to edit",
                        project_ids,
                        format_func=lambda project_id: next(
                            project["title"]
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

                    with st.form("edit_project_form", border=False):

                        edited_title = st.text_input(
                            "Project Title",
                            value=selected_project["title"]
                        )

                        edited_area = st.selectbox(
                            "Research Area",
                            areas,
                            index=areas.index(selected_project["research_area"])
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
                                    edited_title,
                                    edited_description,
                                    edited_objectives,
                                    edited_area
                                )

                                st.success("Project updated successfully!")
                                st.rerun()

        else:
            st.markdown(
                """
                <p class="section-heading">Add a New Project</p>
                <p class="section-sub">Register your first research project to get started.</p>
                """,
                unsafe_allow_html=True
            )

            with st.form("project_form"):

                col1, col2 = st.columns(2, gap="medium")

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

                col3, col4 = st.columns(2, gap="medium")

                with col3:
                    description = st.text_area("Project Description")
                with col4:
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
                            title,
                            description,
                            objectives,
                            research_area,
                            researcher_id
                        )

                        st.success("Project added successfully!")
                        st.rerun()

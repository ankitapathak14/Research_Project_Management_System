import html
import os
import uuid
import streamlit as st

from database import (
    get_projects,
    add_document,
    get_documents,
    update_document_feedback
)


def show_documents():

    user = st.session_state["user"]
    role = user["role"]

    st.markdown(
        """
        <div class="page-header">
            <p class="section-label">DOCUMENTS</p>
            <h1>Document and Feedback Management</h1>
            <p class="page-subtitle">Upload research documents and manage supervisor feedback.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # RESEARCHER VIEW

    if role == "Researcher":

        researcher_id = user["user_id"]
        projects = get_projects(researcher_id)
        documents_list = get_documents(researcher_id)

        st.markdown(
            """
            <p class="section-heading">My Uploaded Documents</p>
            <p class="section-sub">View your submitted files and supervisor feedback.</p>
            """,
            unsafe_allow_html=True
        )

    # SUPERVISOR VIEW

    elif role == "Supervisor":

        documents_list = get_documents()

        st.markdown(
            """
            <p class="section-heading">Uploaded Research Documents</p>
            <p class="section-sub">Review submitted research documents and provide feedback.</p>
            """,
            unsafe_allow_html=True
        )

    # ADMINISTRATOR VIEW

    elif role == "Administrator":

        documents_list = get_documents()

        st.markdown(
            """
            <p class="section-heading">All Research Documents</p>
            <p class="section-sub">View uploaded documents and their feedback.</p>
            """,
            unsafe_allow_html=True
        )

    else:
        st.error("You do not have permission to access this page.")
        return

    # DISPLAY DOCUMENTS

    if documents_list:

        document_data = []

        for document in documents_list:

            document_data.append({
                "Document ID": document["document_id"],
                "Project": document["project_title"],
                "Document Title": document["document_title"],
                "File Name": document["file_name"],
                "Feedback": document["feedback"]
            })

        st.dataframe(
            document_data,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No documents have been uploaded yet.")

    # RESEARCHER UPLOAD DOCUMENT

    if role == "Researcher":

        st.write("")
        st.markdown(
            """
            <p class="section-heading">Upload Research Document</p>
            <p class="section-sub">Submit a PDF or DOCX document for supervisor review.</p>
            """,
            unsafe_allow_html=True
        )

        if projects:

            project_options = {
                project["title"]: project["id"]
                for project in projects
            }

            with st.form("document_upload_form"):

                col1, col2 = st.columns(2, gap="large")

                with col1:
                    selected_project = st.selectbox(
                        "Select Research Project",
                        list(project_options.keys())
                    )

                    document_title = st.text_input("Document Title")

                with col2:
                    uploaded_file = st.file_uploader(
                        "Upload Document",
                        type=["pdf", "docx"]
                    )

                submit = st.form_submit_button("Upload Document")

                if submit:

                    if not document_title.strip():
                        st.error("Please enter a document title.")

                    elif uploaded_file is None:
                        st.error("Please select a document to upload.")

                    else:

                        os.makedirs("uploads", exist_ok=True)

                        extension = os.path.splitext(uploaded_file.name)[1]

                        stored_filename = str(uuid.uuid4()) + extension

                        file_path = os.path.join(
                            "uploads",
                            stored_filename
                        )

                        with open(file_path, "wb") as file:
                            file.write(uploaded_file.getbuffer())

                        project_id = project_options[selected_project]

                        add_document(
                            project_id,
                            document_title,
                            uploaded_file.name,
                            file_path
                        )

                        st.success("Document uploaded successfully!")
                        st.rerun()

        else:
            st.info("Please create a research project before uploading documents.")

    # ONLY SUPERVISORS CAN PROVIDE FEEDBACK

    if role == "Supervisor" and documents_list:

        st.write("")
        st.markdown(
            """
            <p class="section-heading">Supervisor Review</p>
            <p class="section-sub">Select a submitted document to add or update feedback.</p>
            """,
            unsafe_allow_html=True
        )

        with st.container(border=True):

            col_left, col_right = st.columns([1, 1.4], gap="large")

            with col_left:

                document_options = {
                    f'{document["document_title"]} (ID: {document["document_id"]})':
                    document["document_id"]
                    for document in documents_list
                }

                selected_document = st.selectbox(
                    "Select Document to Review",
                    list(document_options.keys())
                )

                selected_document_id = document_options[selected_document]

                selected_data = next(
                    document
                    for document in documents_list
                    if document["document_id"] == selected_document_id
                )

                st.markdown(
                    f"""
                    <div class="detail-box">
                        <div class="detail-box-label">Document Metadata</div>
                        <strong>Project:</strong> {html.escape(selected_data["project_title"])}<br>
                        <strong>File:</strong> {html.escape(selected_data["file_name"])}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with col_right:

                feedback = st.text_area(
                    "Supervisor Feedback",
                    value=selected_data["feedback"],
                    height=135
                )

                if st.button("Save Feedback", width="stretch"):

                    if not feedback.strip():
                        st.error("Please enter feedback.")

                    else:
                        update_document_feedback(
                            selected_document_id,
                            feedback
                        )

                        st.success("Feedback saved successfully!")
                        st.rerun()

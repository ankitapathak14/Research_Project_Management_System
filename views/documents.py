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


def _render_download_button(doc):
    file_path = doc.get("file_path", "")
    file_name = doc.get("file_name", "document")

    if file_path and os.path.exists(file_path):
        with open(file_path, "rb") as f:
            file_bytes = f.read()
        st.download_button(
            label=f"Download {file_name}",
            data=file_bytes,
            file_name=file_name,
            mime="application/octet-stream",
            width="stretch",
            key=f'dl_doc_{doc["document_id"]}'
        )
    else:
        st.warning("The uploaded file could not be found on disk.")


def show_documents():

    user = st.session_state["user"]
    role = user["role"]

    flash_msg = st.session_state.pop("doc_flash_success", None)

    st.markdown(
        """
        <div class="page-header">
            <p class="section-label">DOCUMENTS</p>
            <h1>Document and Feedback Management</h1>
            <p class="page-subtitle">Upload, access, and review research documents and supervisor feedback.</p>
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
        documents_list = get_documents(researcher_id=researcher_id)

        st.markdown(
            """
            <p class="section-heading">My Uploaded Documents</p>
            <p class="section-sub">View your submitted files, download copies, and read supervisor feedback.</p>
            """,
            unsafe_allow_html=True
        )

    elif role == "Supervisor":

        documents_list = get_documents(supervisor_id=user["user_id"])

        st.markdown(
            """
            <p class="section-heading">Uploaded Research Documents</p>
            <p class="section-sub">Download submitted documents and provide feedback to researchers.</p>
            """,
            unsafe_allow_html=True
        )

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

        document_data = [
            {
                "Document ID": document["document_id"],
                "Project": document["project_title"],
                "Document Title": document["document_title"],
                "File Name": document["file_name"],
                "Feedback": document["feedback"]
            }
            for document in documents_list
        ]

        st.dataframe(
            document_data,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No documents have been uploaded yet.")

    # RESEARCHER: ACCESS DOCUMENTS & READ FEEDBACK + UPLOAD

    if role == "Researcher":

        if documents_list:
            st.markdown(
                """
                <p class="section-heading">Access Document & Supervisor Feedback</p>
                <p class="section-sub">Select a document to download it or read full feedback.</p>
                """,
                unsafe_allow_html=True
            )

            with st.container(border=True):
                doc_options = {
                    f'{d["document_title"]} ({d["file_name"]}) — ID: {d["document_id"]}': d["document_id"]
                    for d in documents_list
                }

                col_a, col_b = st.columns([1, 1.35], gap="large")
                with col_a:
                    selected_doc_label = st.selectbox(
                        "Select Document",
                        list(doc_options.keys()),
                        key="res_doc_select"
                    )
                    selected_doc = next(
                        d for d in documents_list
                        if d["document_id"] == doc_options[selected_doc_label]
                    )
                    _render_download_button(selected_doc)

                with col_b:
                    st.markdown(
                        f"""
                        <div class="detail-box">
                            <div class="detail-box-label">Project: {html.escape(selected_doc["project_title"])} · Supervisor Feedback</div>
                            {html.escape(selected_doc["feedback"])}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        st.markdown(
            """
            <p class="section-heading">Upload Research Document</p>
            <p class="section-sub">Submit a PDF or DOCX document for supervisor review.</p>
            """,
            unsafe_allow_html=True
        )

        if projects:

            project_options = {
                f'{project["title"]} (ID: {project["id"]})': project["id"]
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
                            document_title.strip(),
                            uploaded_file.name,
                            file_path
                        )

                        st.session_state["doc_flash_success"] = "Document uploaded successfully!"
                        st.rerun()

        else:
            st.info("Please create a research project before uploading documents.")

    # SUPERVISOR: DOWNLOAD DOCUMENT & PROVIDE FEEDBACK

    elif role == "Supervisor" and documents_list:

        st.markdown(
            """
            <p class="section-heading">Supervisor Review</p>
            <p class="section-sub">Select a submitted document to download and record feedback.</p>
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

                _render_download_button(selected_data)

            with col_right:

                initial_feedback = (
                    "" if selected_data["feedback"] == "No feedback yet"
                    else selected_data["feedback"]
                )

                feedback = st.text_area(
                    "Supervisor Feedback",
                    value=initial_feedback,
                    height=135,
                    key=f"sup_feedback_text_{selected_document_id}"
                )

                if st.button("Save Feedback", width="stretch"):

                    if not feedback.strip():
                        st.error("Please enter feedback.")

                    else:
                        update_document_feedback(
                            selected_document_id,
                            feedback.strip()
                        )

                        st.session_state["doc_flash_success"] = "Feedback saved successfully!"
                        st.rerun()

    # ADMINISTRATOR: DOWNLOAD ACCESS

    elif role == "Administrator" and documents_list:

        st.markdown(
            """
            <p class="section-heading">Access Document</p>
            <p class="section-sub">Select a document to download a copy.</p>
            """,
            unsafe_allow_html=True
        )

        with st.container(border=True):
            doc_options = {
                f'{d["document_title"]} ({d["file_name"]}) — ID: {d["document_id"]}': d["document_id"]
                for d in documents_list
            }
            selected_doc_label = st.selectbox(
                "Select Document",
                list(doc_options.keys()),
                key="admin_doc_select"
            )
            selected_doc = next(
                d for d in documents_list
                if d["document_id"] == doc_options[selected_doc_label]
            )
            _render_download_button(selected_doc)

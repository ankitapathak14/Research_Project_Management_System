import html
import streamlit as st

from views import research_proj, proposal_rev
from views import milestones, documents, reports
from views import auth

from views.researcher import dashboard as researcher_dashboard
from views.supervisor import dashboard as supervisor_dashboard
from views.admin import dashboard as admin_dashboard


st.set_page_config(
    page_title="RPMS | Research Management",
    page_icon="📚",
    layout="wide"
)

# Load CSS
with open("style.css", "r", encoding="utf-8") as file:
    css = file.read()

st.markdown(
    f"<style>{css}</style>",
    unsafe_allow_html=True
)

# Authentication check
if "user" not in st.session_state:
    auth.show_auth()
    st.stop()


# Logged-in user
user = st.session_state["user"]
role = user["role"]


# Sidebar
st.sidebar.markdown(
    """
    <div class="sidebar-brand">
        <p class="sidebar-brand-title">📚 RPMS</p>
        <p class="sidebar-brand-sub">Research Project Management</p>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.markdown(
    f"""
    <div class="sidebar-user-card">
        <p class="sidebar-user-label">Signed in as</p>
        <p class="sidebar-user-name">{html.escape(user["name"])}</p>
        <span class="role-pill">{html.escape(role)}</span>
    </div>
    """,
    unsafe_allow_html=True
)

if st.sidebar.button("Logout", width="stretch"):
    del st.session_state["user"]
    st.rerun()

st.sidebar.markdown("---")


# Role-based navigation (basic status tracking only, no notifications)

if role == "Researcher":

    pages = [
        "Dashboard",
        "Research Projects",
        "Proposal Review",
        "Milestones",
        "Documents & Feedback",
        "Reports"
    ]

elif role == "Supervisor":

    pages = [
        "Dashboard",
        "Research Projects",
        "Proposal Review",
        "Milestones",
        "Documents & Feedback",
        "Reports"
    ]

elif role == "Administrator":

    pages = [
        "Dashboard",
        "Research Projects",
        "Reports"
    ]

else:
    st.error("Invalid user role.")
    st.stop()


page = st.sidebar.radio(
    "NAVIGATION",
    pages
)

st.sidebar.markdown("---")
st.sidebar.caption("Research Management Portal")
st.sidebar.caption("Academic RPMS")


# Page routing

if page == "Dashboard":

    if role == "Researcher":
        researcher_dashboard.show_dashboard()

    elif role == "Supervisor":
        supervisor_dashboard.show_dashboard()

    elif role == "Administrator":
        admin_dashboard.show_dashboard()


elif page == "Research Projects":
    research_proj.show_research_projects()


elif page == "Proposal Review":
    proposal_rev.show_proposal_review()


elif page == "Milestones":
    milestones.show_milestones()


elif page == "Documents & Feedback":
    documents.show_documents()


elif page == "Reports":
    reports.show_reports()

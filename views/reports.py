import csv
import io
import altair as alt
import pandas as pd
import streamlit as st

from database import (
    get_projects,
    get_proposals,
    get_milestones,
    get_documents,
    get_project_reports
)


def _to_csv_bytes(rows):
    if not rows:
        return b""
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


def show_reports():

    user = st.session_state["user"]
    role = user["role"]

    st.markdown(
        """
        <div class="page-header">
            <p class="section-label">REPORTS</p>
            <h1>Research Reports</h1>
            <p class="page-subtitle">Live project, proposal, milestone, and document reports from the database.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if role == "Researcher":
        rid = user["user_id"]
        projects = get_projects(researcher_id=rid)
        proposals = get_proposals(researcher_id=str(rid))
        milestones = get_milestones(researcher_id=rid)
        documents = get_documents(researcher_id=rid)
        report_rows = get_project_reports(researcher_id=rid)

    elif role == "Supervisor":
        sid = user["user_id"]
        projects = get_projects(supervisor_id=sid)
        proposals = get_proposals(supervisor_id=sid)
        milestones = get_milestones(supervisor_id=sid)
        documents = get_documents(supervisor_id=sid)
        report_rows = get_project_reports(supervisor_id=sid)

    elif role == "Administrator":
        projects = get_projects()
        proposals = get_proposals()
        milestones = get_milestones()
        documents = get_documents()
        report_rows = get_project_reports()

    else:
        st.error("You do not have permission to access this page.")
        return

    # Aggregate summary metrics from actual DB records
    total_projects = len(projects)
    avg_progress = (
        round(sum(int(p["progress"]) for p in projects) / total_projects)
        if total_projects else 0
    )
    approved_proposals = sum(1 for p in proposals if p["status"] == "Approved")
    completed_milestones = sum(1 for m in milestones if m["status"] == "Completed")
    reviewed_documents = sum(1 for d in documents if d["feedback"] != "No feedback yet")

    col1, col2, col3, col4 = st.columns(4, gap="medium")

    metrics = [
        ("📁", "Projects Tracked", total_projects),
        ("📈", "Avg. Completion", f"{avg_progress}%"),
        ("🎯", "Milestones Done", f"{completed_milestones}/{len(milestones)}"),
        ("📄", "Docs Reviewed", f"{reviewed_documents}/{len(documents)}")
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

    # Visual Charts Section
    col_ms_chart, col_status_chart = st.columns([1.2, 1], gap="large")

    with col_ms_chart:
        st.markdown(
            """
            <p class="section-heading">Milestone Progress Chart</p>
            <p class="section-sub">Completion percentage (0–100%) per milestone.</p>
            """,
            unsafe_allow_html=True
        )

        if milestones:
            project_filter_options = {"All Projects": None}
            for p in projects:
                project_filter_options[f'{p["title"]} (ID: {p["id"]})'] = p["id"]

            selected_proj_label = st.selectbox(
                "Select Project",
                list(project_filter_options.keys()),
                key="report_ms_project_filter"
            )
            selected_pid = project_filter_options[selected_proj_label]

            filtered_milestones = (
                [m for m in milestones if m["project_id"] == selected_pid]
                if selected_pid is not None
                else milestones
            )

            if filtered_milestones:
                ms_chart_df = pd.DataFrame([
                    {
                        "Milestone": f'{m["milestone_title"]} (#{m["milestone_id"]})',
                        "Project": m["title"],
                        "Progress (%)": int(m["progress"]),
                        "Status": m["status"]
                    }
                    for m in filtered_milestones
                ])

                ms_chart = (
                    alt.Chart(ms_chart_df)
                    .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4, color="#2563EB")
                    .encode(
                        x=alt.X("Progress (%):Q", scale=alt.Scale(domain=[0, 100]), title="Completion (%)"),
                        y=alt.Y("Milestone:N", sort=None, title=None),
                        tooltip=["Milestone:N", "Project:N", "Status:N", "Progress (%):Q"]
                    )
                    .properties(height=max(220, min(420, len(ms_chart_df) * 28)))
                    .configure_view(strokeWidth=0)
                    .configure_axis(labelColor="#334155", titleColor="#475569", gridColor="#E2E8F0")
                )
                st.altair_chart(ms_chart, width="stretch")
            else:
                st.info("No milestones found for the selected project.")
        else:
            st.info("No milestones available to chart yet.")

    with col_status_chart:
        st.markdown(
            """
            <p class="section-heading">Project & Proposal Status Breakdown</p>
            <p class="section-sub">Counts across project and proposal lifecycle statuses.</p>
            """,
            unsafe_allow_html=True
        )

        status_rows = [
            {"Category": "Projects", "Status": "Pending", "Count": sum(1 for p in projects if p["status"] == "Pending")},
            {"Category": "Projects", "Status": "In Progress", "Count": sum(1 for p in projects if p["status"] == "In Progress")},
            {"Category": "Projects", "Status": "Completed", "Count": sum(1 for p in projects if p["status"] == "Completed")},
            {"Category": "Proposals", "Status": "Pending", "Count": sum(1 for p in proposals if p["status"] == "Pending")},
            {"Category": "Proposals", "Status": "Approved", "Count": approved_proposals},
            {"Category": "Proposals", "Status": "Rejected", "Count": sum(1 for p in proposals if p["status"] == "Rejected")}
        ]

        if projects or proposals:
            status_df = pd.DataFrame(status_rows)
            status_chart = (
                alt.Chart(status_df)
                .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
                .encode(
                    x=alt.X("Status:N", sort=["Pending", "In Progress", "Completed", "Approved", "Rejected"], axis=alt.Axis(labelAngle=0, title=None)),
                    xOffset="Category:N",
                    y=alt.Y("Count:Q", axis=alt.Axis(tickMinStep=1, title="Count")),
                    color=alt.Color(
                        "Category:N",
                        scale=alt.Scale(domain=["Projects", "Proposals"], range=["#2563EB", "#64748B"]),
                        legend=alt.Legend(orient="bottom", title=None)
                    ),
                    tooltip=["Category:N", "Status:N", "Count:Q"]
                )
                .properties(height=285)
                .configure_view(strokeWidth=0)
                .configure_axis(labelColor="#334155", titleColor="#475569", gridColor="#E2E8F0")
            )
            st.altair_chart(status_chart, width="stretch")
        else:
            st.info("No project or proposal data available to chart yet.")

    # Filter & export bar
    st.markdown(
        """
        <p class="section-heading">Project Progress & Status Report</p>
        <p class="section-sub">Filter report records or export the summary to CSV.</p>
        """,
        unsafe_allow_html=True
    )

    if report_rows:
        col_f1, col_f2, col_exp = st.columns([1, 1, 1], gap="medium")

        with col_f1:
            statuses = ["All"] + sorted({r["Project Status"] for r in report_rows})
            selected_status = st.selectbox("Filter by Project Status", statuses)

        with col_f2:
            areas = ["All"] + sorted({r["Research Area"] for r in report_rows})
            selected_area = st.selectbox("Filter by Research Area", areas)

        filtered_rows = [
            r for r in report_rows
            if (selected_status == "All" or r["Project Status"] == selected_status)
            and (selected_area == "All" or r["Research Area"] == selected_area)
        ]

        with col_exp:
            st.markdown('<div style="height: 1.7rem;"></div>', unsafe_allow_html=True)
            st.download_button(
                label="Download CSV Report",
                data=_to_csv_bytes(filtered_rows),
                file_name="rpms_project_report.csv",
                mime="text/csv",
                width="stretch",
                disabled=(len(filtered_rows) == 0)
            )

        if filtered_rows:
            st.dataframe(
                filtered_rows,
                hide_index=True,
                width="stretch"
            )
        else:
            st.info("No projects match the selected filters.")
    else:
        st.info("No project data is available to generate reports yet.")

    # Secondary breakdowns: Proposals & Milestones
    col_p, col_m = st.columns(2, gap="large")

    with col_p:
        st.markdown(
            """
            <p class="section-heading">Proposal Summary</p>
            <p class="section-sub">Breakdown of submitted proposal review statuses.</p>
            """,
            unsafe_allow_html=True
        )

        if proposals:
            proposal_summary = [
                {"Status": "Approved", "Count": approved_proposals},
                {"Status": "Pending", "Count": sum(1 for p in proposals if p["status"] == "Pending")},
                {"Status": "Rejected", "Count": sum(1 for p in proposals if p["status"] == "Rejected")}
            ]
            st.dataframe(proposal_summary, hide_index=True, width="stretch")
        else:
            st.info("No proposals recorded yet.")

    with col_m:
        st.markdown(
            """
            <p class="section-heading">Milestone Summary</p>
            <p class="section-sub">Breakdown of milestone completion across projects.</p>
            """,
            unsafe_allow_html=True
        )

        if milestones:
            milestone_summary = [
                {"Status": "Completed", "Count": completed_milestones},
                {"Status": "In Progress", "Count": sum(1 for m in milestones if m["status"] == "In Progress")},
                {"Status": "Pending", "Count": sum(1 for m in milestones if m["status"] == "Pending")}
            ]
            st.dataframe(milestone_summary, hide_index=True, width="stretch")
        else:
            st.info("No milestones recorded yet.")

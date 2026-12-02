import streamlit as st
from database import register_user, login_user


def show_auth():

    _, center_col, _ = st.columns([1, 1.35, 1])

    with center_col:

        st.markdown(
            """
            <div class="auth-header">
                <div class="auth-logo">📚</div>
                <h1 class="auth-title">Research Project Management System</h1>
                <p class="auth-subtitle">Sign in or create an account to continue.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        with st.container(border=True):

            choice = st.radio(
                "Choose an option",
                ["Login", "Register"],
                horizontal=True,
                label_visibility="collapsed"
            )

            st.divider()

            if choice == "Register":

                st.markdown('<p class="card-title">Create an Account</p>', unsafe_allow_html=True)
                st.markdown(
                    '<p class="card-subtitle">Register as a Researcher or Supervisor to access the portal.</p>',
                    unsafe_allow_html=True
                )

                with st.form("register_form", border=False):

                    name = st.text_input("Full Name")
                    email = st.text_input("Email Address")
                    role = st.selectbox("Role", ["Researcher", "Supervisor"])
                    password = st.text_input(
                        "Password",
                        type="password"
                    )

                    confirm_password = st.text_input(
                        "Confirm Password",
                        type="password"
                    )

                    submit = st.form_submit_button("Register", width="stretch")

                    if submit:

                        if not name.strip() or not email.strip() or not password:
                            st.error("Please fill in all fields.")

                        elif password != confirm_password:
                            st.error("Passwords do not match.")

                        else:
                            success = register_user(
                                name.strip(),
                                email.strip().lower(),
                                password,
                                role
                            )

                            if success:
                                st.success("Registration successful! Please switch to Login to sign in.")

                            else:
                                st.error("This email is already registered.")

            else:

                st.markdown('<p class="card-title">Sign In</p>', unsafe_allow_html=True)
                st.markdown(
                    '<p class="card-subtitle">Enter your institutional credentials to access the portal.</p>',
                    unsafe_allow_html=True
                )

                with st.form("login_form", border=False):

                    email = st.text_input("Email Address")
                    password = st.text_input(
                        "Password",
                        type="password"
                    )

                    submit = st.form_submit_button("Login", width="stretch")

                    if submit:

                        user = login_user(
                            email.strip().lower(),
                            password
                        )

                        if user:
                            st.session_state["user"] = user
                            st.rerun()

                        else:
                            st.error("Invalid email or password.")

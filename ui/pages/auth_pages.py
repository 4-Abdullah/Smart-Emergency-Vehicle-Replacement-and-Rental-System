import streamlit as st
from auth.session import current_user, login_user, logout_user
from services.auth_service import AuthService

def login():
    st.title("Sign in")
    with st.form("login_form"):
        email = st.text_input("Email", autocomplete="email")
        password = st.text_input("Password", type="password", autocomplete="current-password")
        submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)
    if submitted:
        user = AuthService().login(email, password)
        if user:
            login_user(user)
            st.success("You are signed in.")
            st.rerun()
        else:
            st.error("Email or password is incorrect, or the account is inactive.")

def register():
    st.title("Create an account")
    role_label = st.radio("Account type", ["Customer", "Rental provider"], horizontal=True)
    with st.form("register_form"):
        name = st.text_input("Full name")
        email = st.text_input("Email", autocomplete="email")
        phone = st.text_input("Phone (optional)")
        password = st.text_input("Password (minimum 10 characters)", type="password", autocomplete="new-password")
        confirm = st.text_input("Confirm password", type="password", autocomplete="new-password")
        submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)
    if submitted:
        if password != confirm:
            st.error("Passwords do not match.")
            return
        try:
            user = AuthService().register(name, email, password, phone, "provider" if role_label == "Rental provider" else "customer")
            login_user(user)
            st.success("Account created.")
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))

def profile():
    user = current_user()
    if not user:
        st.info("Sign in to view your profile.")
        return
    st.title("My profile")
    st.caption(f"Account role: {user.role.title()}")
    with st.form("profile_form"):
        name = st.text_input("Full name", value=user.full_name)
        email = st.text_input("Email", value=user.email, disabled=True)
        phone = st.text_input("Phone", value=user.phone or "")
        submitted = st.form_submit_button("Save profile", type="primary")
    if submitted:
        try:
            AuthService().update_profile(user.id, name, phone)
            st.success("Profile updated.")
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))

def logout():
    logout_user()
    st.success("Signed out.")
    st.rerun()

import streamlit as st
from auth.session import current_user

def render():
    user = current_user()
    if user is None:
        st.info("Sign in to view your dashboard.")
        return
    st.title(f"Welcome, {user.full_name}")
    st.write(f"Your account type is **{user.role.title()}**.")
    if user.role == "customer":
        st.info("Your vehicle search and booking tools will be added in later phases.")
    elif user.role == "provider":
        st.info("Your vehicle and rental management tools will be added in later phases.")
    else:
        st.info("Administrative management tools will be added in later phases.")

import streamlit as st
from auth.session import current_user

def require_login():
    user = current_user()
    if user is None:
        st.warning("Please log in to access this page.")
        st.stop()
    return user

def require_role(*roles):
    user = require_login()
    if user.role not in roles:
        st.error("You do not have permission to access this page.")
        st.stop()
    return user

import streamlit as st
from services.auth_service import AuthService

def current_user():
    user_id = st.session_state.get("user_id")
    if not user_id:
        return None
    user = AuthService().get_user(int(user_id))
    if user is None or not user.is_active:
        st.session_state.pop("user_id", None)
        return None
    return user

def login_user(user):
    st.session_state["user_id"] = user.id

def logout_user():
    st.session_state.pop("user_id", None)

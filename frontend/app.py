import streamlit as st
import requests
import pandas as pd

API_URL = "http://localhost:9000"

st.set_page_config(page_title="AutoGalileo Cloud", layout="wide")
st.title("🌍 AutoGalileo Cloud - Esther Edition")

if "user_id" not in st.session_state:
    st.session_state["user_id"] = None

# Login/Register
if not st.session_state["user_id"]:
    choice = st.radio("Choose action", ["Login", "Register"])
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    email = st.text_input("Email (only for register)") if choice == "Register" else None

    if st.button(choice):
        if choice == "Login":
            res = requests.post(f"{API_URL}/login", data={"username": username, "password": password})
            if res.json()["msg"] == "Login successful":
                st.session_state["user_id"] = res.json()["user_id"]
                st.success("Logged in!")
            else:
                st.error("Invalid credentials")
        else:
            res = requests.post(f"{API_URL}/register", data={"username": username, "password": password, "email": email})
            st.info(res.json()["msg"])
else:
    st.sidebar.write(f"Welcome {username} 👋")
    st.sidebar.button("Logout", on_click=lambda: st.session_state.update({"user_id": None}))

    st.subheader("📂 Upload Dataset")
    file = st.file_uploader("Upload CSV", type=["csv"])
    if file:
        res = requests.post(f"{API_URL}/upload-dataset", data={"user_id": st.session_state["user_id"]}, files={"file": file.getvalue()})
        st.success(res.json()["msg"])

import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.title("Codebase Chat Assistant")

st.header("Upload Codebase")
uploaded_file = st.file_uploader("Upload ZIP file", type="zip")
if st.button("Upload"):
    if uploaded_file:
        files = {
            "zip_file": (uploaded_file.name, uploaded_file, "application/zip")
        }
        resp = requests.post(f"{API_URL}/upload", files=files)
        st.write(resp.json())

st.header("Ask Questions")
question = st.text_input("Enter your question")
if st.button("Ask"):
    if question:
        resp = requests.post(f"{API_URL}/chat", json={"question": question})
        st.write(resp.json().get("answer", "No answer received"))

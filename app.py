import streamlit as st
import requests
import time
import PyPDF2

st.set_page_config(page_title="AI Intellectual", layout="wide")

st.title("🧠 AI Intellectual")
st.caption("ChatGPT-style AI with PDF understanding")

# Chat sessions
if "chats" not in st.session_state:
    st.session_state.chats = {"Chat 1": []}

if "current_chat" not in st.session_state:
    st.session_state.current_chat = "Chat 1"

if "pdf_text" not in st.session_state:
    st.session_state.pdf_text = ""

# Sidebar
st.sidebar.title("💬 Chats")

# New chat
if st.sidebar.button("➕ New Chat"):
    new_chat = f"Chat {len(st.session_state.chats)+1}"
    st.session_state.chats[new_chat] = []
    st.session_state.current_chat = new_chat

# Select chat
selected_chat = st.sidebar.selectbox(
    "Select Chat",
    list(st.session_state.chats.keys())
)

st.session_state.current_chat = selected_chat
messages = st.session_state.chats[selected_chat]

# Clear chat
if st.sidebar.button("🗑 Clear Chat"):
    st.session_state.chats[selected_chat] = []

# 📄 Upload PDF
uploaded_file = st.sidebar.file_uploader("Upload PDF", type="pdf")

if uploaded_file:
    pdf_reader = PyPDF2.PdfReader(uploaded_file)
    text = ""

    for page in pdf_reader.pages:
        if page.extract_text():
            text += page.extract_text()

    st.session_state.pdf_text = text
    st.sidebar.success("PDF loaded!")

# Display chat
for msg in messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Input
user_input = st.chat_input("Type your message...")

if user_input:
    messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.write(user_input)

    # 🔥 Add PDF context if exists
    if st.session_state.pdf_text:
        final_input = f"Answer based on this document:\n{st.session_state.pdf_text[:2000]}\n\nQuestion: {user_input}"
    else:
        final_input = user_input

    try:
        response = requests.get(
            "http://127.0.0.1:8000/chat",
            params={
                "user_id": selected_chat,
                "message": final_input
            }
        )

        data = response.json()
        reply = data.get("response", "No response")

    except Exception as e:
        reply = f"Error: {e}"

    # Typing animation
    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_text = ""

        for char in reply:
            full_text += char
            placeholder.write(full_text)
            time.sleep(0.01)

    messages.append({"role": "assistant", "content": reply})
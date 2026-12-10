import streamlit as st
import requests
import os
from dotenv import load_dotenv

load_dotenv()

# Get API key
try:
    api_key = st.secrets["OPENROUTER_API_KEY"]
except (KeyError, FileNotFoundError):
    api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    st.error("OpenRouter API key is missing!")
    st.stop()

st.title("🤖 Normal AI Chatbot")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.write(message["content"])

# User input
user_input = st.chat_input("Ask anything...")

if user_input:

    # Store user message
    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )

    with st.chat_message("user"):
        st.write(user_input)

    # OpenRouter API
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "openai/gpt-4o-mini",
        "messages": st.session_state.messages
    }

    with st.chat_message("assistant"):

        with st.spinner("AI is thinking..."):

            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=data
            )

            result = response.json()

            ai_response = result["choices"][0]["message"]["content"]

            st.write(ai_response)

    # Store AI response
    st.session_state.messages.append(
        {"role": "assistant", "content": ai_response}
    )
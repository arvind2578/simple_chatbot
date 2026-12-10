import streamlit as st
import requests
import os
from dotenv import load_dotenv

# Get API key
try:
    api_key = st.secrets["OPENROUTER_API_KEY"]
except (KeyError, FileNotFoundError):
    api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    st.error("OpenRouter API key is missing!")
    st.stop()
    

if not api_key:
    try:
        api_key = str(st.secrets["OPENROUTER_API_KEY"]).strip()
    except (KeyError, FileNotFoundError):
        api_key = ""

st.set_page_config(page_title="AI Chatbox", page_icon=":material/chat:", layout="centered")

with st.container(key="page_header"):
    st.title("AI Chatbox", text_alignment="center")

if not api_key:
    st.sidebar.header("API setup")
    api_key = st.sidebar.text_input(
        "OpenRouter API key",
        type="password",
        key="openrouter_api_key",
        help="Stored only in this browser session.",
        placeholder="sk-or-v1-...",
    ).strip()

st.html("""
<style>
.stApp {
    background:
        radial-gradient(circle at 12% 8%, rgba(56, 189, 248, 0.30), transparent 24rem),
        radial-gradient(circle at 88% 18%, rgba(168, 85, 247, 0.24), transparent 26rem),
        radial-gradient(circle at 55% 100%, rgba(14, 165, 233, 0.16), transparent 30rem),
        linear-gradient(145deg, #07111f 0%, #101827 52%, #1a1028 100%);
}

.st-key-page_header {
    width: fit-content;
    margin: 0 auto 1rem;
    padding: 0.55rem 1.35rem;
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 999px;
    background: linear-gradient(
        135deg,
        rgba(255, 255, 255, 0.10),
        rgba(255, 255, 255, 0.035)
    );
    box-shadow:
        0 0.75rem 2.25rem rgba(3, 7, 18, 0.28),
        inset 0 1px 0 rgba(255, 255, 255, 0.14);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
}

.st-key-page_header h1 {
    margin: 0;
    font-size: clamp(1.65rem, 4vw, 2.25rem);
    letter-spacing: -0.035em;
    background: linear-gradient(90deg, #e0f2fe, #ddd6fe, #e0f2fe);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}

.st-key-chat_shell {
    min-height: 22rem;
    max-height: 58vh;
    overflow-y: auto;
    padding: 1.25rem;
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 1.5rem;
    background: linear-gradient(
        145deg,
        rgba(255, 255, 255, 0.095),
        rgba(15, 23, 42, 0.38)
    );
    box-shadow:
        0 1.5rem 4.5rem rgba(3, 7, 18, 0.48),
        0 0 0 1px rgba(125, 211, 252, 0.025),
        inset 0 1px 0 rgba(255, 255, 255, 0.12);
    backdrop-filter: blur(22px) saturate(135%);
    -webkit-backdrop-filter: blur(22px) saturate(135%);
}

.st-key-chat_input {
    margin-top: 0.85rem;
    padding: 0.45rem;
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 1.2rem;
    background: linear-gradient(
        135deg,
        rgba(30, 41, 59, 0.78),
        rgba(15, 23, 42, 0.72)
    );
    box-shadow:
        0 1.1rem 3rem rgba(3, 7, 18, 0.42),
        inset 0 1px 0 rgba(255, 255, 255, 0.10);
    backdrop-filter: blur(24px) saturate(140%);
    -webkit-backdrop-filter: blur(24px) saturate(140%);
}

.stChatMessage {
    border: 1px solid rgba(255, 255, 255, 0.11);
    border-radius: 1.1rem;
    background: rgba(255, 255, 255, 0.065);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.055);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
}

.stSpinner {
    border-radius: 1rem;
}

@media (max-width: 640px) {
    .st-key-chat_shell {
        min-height: 18rem;
        max-height: 55vh;
        padding: 0.85rem;
        border-radius: 1.15rem;
    }

    .st-key-page_header {
        max-width: calc(100% - 2rem);
    }
}
</style>
""")

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.container(key="chat_shell"):
    if not st.session_state.messages:
        with st.chat_message("assistant", avatar=":material/robot:"):
            st.write("Hi! I'm ready to chat. Ask me a question to get started.")

    if not st.session_state.messages:
        st.caption("The chat interface is active. Add an OpenRouter API key to enable replies.")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

user_input = st.chat_input(
    "Type your message here...",
    submit_mode="disable",
    key="chat_input",
)

if user_input:
    if not api_key:
        st.error("OpenRouter API key is missing. Add OPENROUTER_API_KEY to the .env file.")
    else:
        st.session_state.messages.append({"role": "user", "content": user_input})

        with st.chat_message("user"):
            st.write(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = requests.post(
                        "https://openrouter.ai/api/v1/chat/completions",
                        headers={
                            "Authorization": f"Bearer {api_key}",
                            "Content-Type": "application/json",
                        },
                        json={
                            "model": "openai/gpt-4o-mini",
                            "messages": st.session_state.messages,
                        },
                        timeout=60,
                    )
                except requests.Timeout:
                    st.error("The request timed out. Please try again.")
                except requests.RequestException as exc:
                    st.error(f"Could not contact OpenRouter: {exc}")
                else:
                    if response.status_code == 200:
                        try:
                            assistant_response = response.json()["choices"][0]["message"]["content"]
                        except (requests.exceptions.JSONDecodeError, KeyError, IndexError, TypeError):
                            st.error("OpenRouter returned an unexpected response.")
                        else:
                            st.session_state.messages.append(
                                {"role": "assistant", "content": assistant_response}
                            )
                            st.write(assistant_response)
                    else:
                        st.error(
                            f"OpenRouter request failed with status {response.status_code}. "
                            "Please try again."
                        )

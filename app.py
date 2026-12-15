"""
Streamlit UI for Kiwi, an NLP-powered FAQ assistant.
"""

import html
import os

import streamlit as st
from google import genai
from google.genai import errors
from google.genai import types

st.set_page_config(
    page_title="Kiwi AI",
    page_icon="🥝",
    layout="wide",
    initial_sidebar_state="collapsed",
)


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');

    :root {
        --page: #06101d;
        --panel: #0b1728;
        --panel-soft: #101d30;
        --line: rgba(159, 183, 221, 0.13);
        --muted: #8292aa;
        --text: #f4f7fb;
        --green: #b8f164;
        --green-strong: #91df39;
        --blue: #3978ff;
    }

    html, body, [class*="css"] {
        font-family: "DM Sans", sans-serif;
        color: var(--text);
    }

    .stApp {
        background:
            radial-gradient(circle at 13% 2%, rgba(40, 99, 191, 0.18), transparent 27rem),
            radial-gradient(circle at 92% 92%, rgba(25, 71, 143, 0.15), transparent 26rem),
            var(--page);
    }

    [data-testid="stHeader"], [data-testid="stToolbar"], footer {
        display: none;
    }

    .block-container {
        max-width: 1160px !important;
        padding: 28px 24px 28px !important;
    }

    .app-shell {
        min-height: calc(100vh - 56px);
        display: grid;
        grid-template-columns: 280px minmax(0, 1fr);
        overflow: hidden;
        border: 1px solid var(--line);
        border-radius: 28px;
        background: rgba(8, 19, 34, 0.86);
        box-shadow: 0 30px 90px rgba(0, 0, 0, 0.42);
        backdrop-filter: blur(22px);
    }

    .sidebar {
        padding: 30px 22px;
        border-right: 1px solid var(--line);
        background: rgba(7, 16, 29, 0.66);
    }

    .brand {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 38px;
    }

    .brand-mark {
        width: 42px;
        height: 42px;
        display: grid;
        place-items: center;
        border-radius: 14px;
        background: linear-gradient(145deg, #ccff75, #7dda26);
        color: #10200a;
        font-size: 23px;
        box-shadow: 0 8px 24px rgba(151, 227, 61, 0.22);
    }

    .brand-name {
        font-size: 22px;
        font-weight: 700;
        letter-spacing: -0.5px;
    }

    .brand-name span {
        color: var(--green);
    }

    .eyebrow {
        color: #66768e;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.4px;
        text-transform: uppercase;
        margin-bottom: 14px;
    }

    .new-chat {
        width: 100%;
        padding: 13px 14px;
        margin-bottom: 28px;
        border: 1px solid rgba(184, 241, 100, 0.3);
        border-radius: 14px;
        background: rgba(184, 241, 100, 0.08);
        color: var(--green);
        font-size: 14px;
        font-weight: 600;
        text-align: left;
    }

    .side-note {
        padding: 17px;
        border: 1px solid var(--line);
        border-radius: 16px;
        background: rgba(255, 255, 255, 0.025);
        color: var(--muted);
        font-size: 12px;
        line-height: 1.65;
    }

    .side-note strong {
        display: block;
        color: #d7dfeb;
        font-size: 13px;
        margin-bottom: 4px;
    }

    .main-panel {
        min-width: 0;
        display: flex;
        flex-direction: column;
        background:
            radial-gradient(circle at 50% 25%, rgba(67, 119, 222, 0.11), transparent 23rem);
    }

    .topbar {
        min-height: 78px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0 34px;
        border-bottom: 1px solid var(--line);
    }

    .topbar > div {
        width: 100%;
    }

    .topbar-title {
        font-size: 15px;
        font-weight: 600;
    }

    .status {
        display: flex;
        align-items: center;
        gap: 8px;
        color: #91a1b8;
        font-size: 12px;
    }

    .topbar .stButton > button {
        height: 34px;
        padding: 0 14px;
        border: 1px solid var(--line);
        background: rgba(255, 255, 255, 0.035);
        color: #91a1b8;
        font-size: 11px;
    }

    .status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: var(--green-strong);
        box-shadow: 0 0 13px rgba(145, 223, 57, 0.85);
    }

    .chat-area {
        flex: 1;
        width: 100%;
        max-width: 820px;
        margin: 0 auto;
        padding: 34px 36px 18px;
    }

    .welcome {
        padding: 25px 0 20px;
        text-align: center;
    }

    .kiwi-orb {
        width: 84px;
        height: 84px;
        margin: 0 auto 20px;
        position: relative;
        border-radius: 28px;
        background:
            radial-gradient(circle at 34% 28%, rgba(255, 255, 255, 0.85), transparent 10%),
            radial-gradient(circle at 68% 68%, #5aa316, transparent 35%),
            linear-gradient(145deg, #dcff98, #74d82c 58%, #2d741c);
        box-shadow:
            0 18px 44px rgba(110, 210, 39, 0.24),
            inset -10px -12px 26px rgba(20, 74, 10, 0.32),
            inset 8px 8px 22px rgba(255, 255, 255, 0.18);
        transform: rotate(-8deg);
    }

    .kiwi-orb::after {
        content: "";
        position: absolute;
        width: 18px;
        height: 7px;
        right: -5px;
        top: 18px;
        border-radius: 8px;
        background: #dbff91;
        transform: rotate(26deg);
    }

    .welcome h1 {
        margin: 0;
        font-size: clamp(31px, 4vw, 44px);
        line-height: 1.08;
        letter-spacing: -1.8px;
        font-weight: 700;
    }

    .welcome h1 span {
        color: var(--green);
    }

    .welcome p {
        max-width: 510px;
        margin: 13px auto 0;
        color: #8292aa;
        font-size: 14px;
        line-height: 1.6;
    }

    .message-row {
        display: flex;
        margin: 15px 0;
        animation: rise 0.28s ease-out;
    }

    .message-row.user {
        justify-content: flex-end;
    }

    .message {
        max-width: 78%;
        padding: 13px 17px;
        border: 1px solid var(--line);
        border-radius: 18px 18px 18px 5px;
        background: #101d30;
        color: #dce5f2;
        font-size: 14px;
        line-height: 1.65;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
    }

    .message-row.user .message {
        border-color: rgba(57, 120, 255, 0.38);
        border-radius: 18px 18px 5px 18px;
        background: linear-gradient(135deg, #326dea, #2755bd);
        color: #05080d;
    }

    .message-label {
        display: block;
        margin-bottom: 5px;
        color: var(--green);
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.9px;
        text-transform: uppercase;
    }

    .message-row.user .message-label {
        color: #d7e4ff;
    }

    .composer-wrap {
        width: 100%;
        max-width: 820px;
        margin: auto auto 0;
        padding: 10px 36px 28px;
    }

    .quick-prompts {
        display: flex;
        gap: 8px;
        overflow-x: auto;
        margin-bottom: 10px;
        padding-bottom: 2px;
        scrollbar-width: none;
    }

    .quick-prompts::-webkit-scrollbar {
        display: none;
    }

    .quick-prompt {
        flex: 0 0 auto;
        padding: 8px 12px;
        border: 1px solid var(--line);
        border-radius: 999px;
        background: rgba(16, 29, 48, 0.88);
        color: #9aabc1;
        font-size: 11px;
    }

    .stForm {
        padding: 8px;
        border: 1px solid rgba(132, 158, 199, 0.19);
        border-radius: 18px;
        background: rgba(15, 27, 45, 0.94);
        box-shadow: 0 16px 42px rgba(0, 0, 0, 0.22);
    }

    .stTextInput > div > div > input {
        height: 46px;
        border: none !important;
        border-radius: 11px;
        background: #eef3f8 !important;
        color: #05080d !important;
        font-size: 14px;
        padding: 0 14px;
    }

    .stTextInput > div > div > input:focus {
        box-shadow: none !important;
    }

    .stTextInput > div > div > input::placeholder {
        color: #69778a;
    }

    .stButton > button,
    .stFormSubmitButton > button {
        height: 46px;
        border: none;
        border-radius: 13px;
        background: var(--green);
        color: #10200a;
        font-weight: 700;
        transition: 0.2s ease;
    }

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {
        border: none;
        background: #cafb89;
        color: #10200a;
        transform: translateY(-1px);
    }

    .stButton > button:focus:not(:active),
    .stFormSubmitButton > button:focus:not(:active) {
        box-shadow: none;
        border: none;
        color: #10200a;
    }

    .sidebar .stButton > button {
        height: auto;
        padding: 12px 14px;
        border: 1px solid rgba(184, 241, 100, 0.24);
        background: rgba(184, 241, 100, 0.07);
        color: var(--green);
        text-align: left;
    }

    .sidebar .stButton > button:hover {
        border-color: rgba(184, 241, 100, 0.45);
        background: rgba(184, 241, 100, 0.12);
        color: var(--green);
    }

    .composer-caption {
        margin-top: 9px;
        color: #52627a;
        font-size: 10px;
        text-align: center;
    }

    @keyframes rise {
        from { opacity: 0; transform: translateY(8px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @media (max-width: 850px) {
        .block-container {
            padding: 0 !important;
        }

        .topbar {
            min-height: 64px;
            padding: 0 18px;
            border-radius: 0;
        }

        .chat-area {
            padding: 22px 18px 12px;
        }

        .composer-wrap {
            padding: 8px 18px 20px;
        }

        .message {
            max-width: 88%;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


GEMINI_MODEL = "gemini-3.5-flash-lite"
SYSTEM_INSTRUCTION = (
    "You are Kiwi, a friendly and concise AI assistant. Answer the user's "
    "question accurately. If you do not know something, say so. Use short "
    "paragraphs and bullet points when they improve clarity."
)


def get_gemini_api_key() -> str | None:
    key = os.getenv("GEMINI_API_KEY")
    if key:
        return key

    try:
        return st.secrets.get("GEMINI_API_KEY")
    except (FileNotFoundError, KeyError):
        return None


@st.cache_resource
def load_gemini_client(api_key: str) -> genai.Client:
    return genai.Client(api_key=api_key)


def get_gemini_response(
    client: genai.Client,
    messages: list[dict[str, str]],
) -> str:
    history = [
        {
            "role": "user" if message["role"] == "user" else "model",
            "parts": [{"text": message["content"]}],
        }
        for message in messages[-12:]
    ]

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=history,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            temperature=0.4,
        ),
    )
    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")
    return response.text


if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hi! I'm Kiwi. Ask me about orders, shipping, returns, payments, "
                "or anything else in our help center."
            ),
        }
    ]


api_key = get_gemini_api_key()

if api_key:
    st.session_state.gemini_api_key = api_key

with st.sidebar:
    st.markdown("### Connect Gemini")
    if st.session_state.get("gemini_api_key"):
        st.success("Gemini is connected")
        if st.button("Disconnect", use_container_width=True):
            st.session_state.pop("gemini_api_key", None)
            st.rerun()
    else:
        with st.form("gemini_key_form"):
            entered_api_key = st.text_input(
                "Gemini API key",
                type="password",
                help="The key stays in this browser session and is not saved to the project.",
            )
            if st.form_submit_button("Connect", use_container_width=True):
                if entered_api_key.strip():
                    st.session_state.gemini_api_key = entered_api_key.strip()
                    st.rerun()
                else:
                    st.error("Enter a valid Gemini API key.")

gemini_client = (
    load_gemini_client(st.session_state.gemini_api_key)
    if st.session_state.get("gemini_api_key")
    else None
)


def handle_chat_submit() -> None:
    prompt = st.session_state.get("chat_prompt", "").strip()
    if not prompt:
        return

    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.chat_prompt = ""
    st.session_state.pending_response = True


def handle_suggestion(prompt: str) -> None:
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.chat_prompt = ""
    st.session_state.pending_response = True


def complete_pending_response() -> None:
    if not st.session_state.get("pending_response"):
        return

    st.session_state.pending_response = False
    if gemini_client is None:
        answer = (
            "Kiwi is not connected to Gemini yet. Enter your Gemini API key in "
            "the sidebar, then send your question again."
        )
    else:
        try:
            answer = get_gemini_response(gemini_client, st.session_state.messages)
        except (errors.APIError, RuntimeError, ValueError) as error:
            answer = f"Kiwi couldn't complete that request: {error}"
    st.session_state.messages.append({"role": "assistant", "content": answer})


complete_pending_response()


def render_message(role: str, content: str) -> None:
    label = "Kiwi" if role == "assistant" else "You"
    safe_content = html.escape(content).replace("\n", "<br>")
    st.markdown(
        f"""
        <div class="message-row {role}">
            <div class="message">
                <span class="message-label">{label}</span>
                {safe_content}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


st.markdown(
    """
    <div class="main-panel">
        <header class="topbar">
            <div class="topbar-title">Kiwi Assistant</div>
            <div class="status"><span class="status-dot"></span>Online</div>
        </header>
        <div class="chat-area">
            <div class="welcome">
                <div class="kiwi-orb"></div>
                <h1>Hello, ask me <span>anything.</span></h1>
                <p>Fast answers from your store's help center, whenever you need them.</p>
            </div>
    """,
    unsafe_allow_html=True,
)


for message in st.session_state.messages:
    render_message(message["role"], message["content"])


st.markdown("</div>", unsafe_allow_html=True)


st.markdown(
    """
    <div class="composer-wrap">
    """,
    unsafe_allow_html=True,
)

suggestions = [
    "Track my order",
    "Return policy",
    "Shipping times",
    "Payment options",
]
suggestion_cols = st.columns(4, gap="small")
for column, suggestion in zip(suggestion_cols, suggestions):
    with column:
        st.button(
            suggestion,
            key=f"suggestion_{suggestion}",
            use_container_width=True,
            on_click=handle_suggestion,
            args=(suggestion,),
        )


input_col, send_col = st.columns([5, 1], gap="small")
with input_col:
    st.text_input(
        "Message",
        key="chat_prompt",
        placeholder="Ask Kiwi anything...",
        label_visibility="collapsed",
        on_change=handle_chat_submit,
    )
with send_col:
    st.button(
        "Send",
        use_container_width=True,
        on_click=handle_chat_submit,
    )


st.markdown(
    """
        <div class="composer-caption">Kiwi can make mistakes. Check important information.</div>
    </div>
    </div>
    """,
    unsafe_allow_html=True,
)

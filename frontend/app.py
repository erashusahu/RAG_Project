"""
Streamlit frontend for the YouTube RAG chatbot.
"""

import os

import requests
import streamlit as st

API_BASE_URL = os.getenv("RAG_API_BASE_URL", "http://127.0.0.1:8000")
PROCESS_TIMEOUT_SECONDS = 120
CHAT_TIMEOUT_SECONDS = 60


def format_timestamp(seconds: float) -> str:
    """Format seconds into HH:MM:SS or MM:SS."""
    total_seconds = int(seconds)
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def make_youtube_link(video_id: str, seconds: float) -> str:
    """Generate a direct link to the YouTube video at the given timestamp."""
    return f"https://www.youtube.com/watch?v={video_id}&t={int(seconds)}s"

st.set_page_config(
    page_title="YouTube RAG Chatbot",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
    .main .block-container { padding-top: 2rem; max-width: 900px; }
    .main-header {
        text-align: center; padding: 1.5rem 0;
        background: linear-gradient(135deg, #0e7490 0%, #164e63 100%);
        border-radius: 16px; margin-bottom: 2rem; color: white;
    }
    .main-header h1 { margin: 0; font-size: 2.2rem; font-weight: 700; }
    .main-header p { margin: 0.5rem 0 0 0; opacity: 0.9; font-size: 1.05rem; }
    .badge-success {
        display: inline-block; padding: 0.35rem 1rem;
        border-radius: 20px; font-size: 0.85rem; font-weight: 600;
        background: #d4edda; color: #155724;
    }
    .badge-info {
        display: inline-block; padding: 0.35rem 1rem;
        border-radius: 20px; font-size: 0.85rem; font-weight: 600;
        background: #d1ecf1; color: #0c5460;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #042f2e 0%, #134e4a 100%);
    }
    [data-testid="stSidebar"] * { color: #e0f2f1 !important; }
</style>
""",
    unsafe_allow_html=True,
)

# Session state
if "video_id" not in st.session_state:
    st.session_state.video_id = None
if "video_processed" not in st.session_state:
    st.session_state.video_processed = False
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "num_chunks" not in st.session_state:
    st.session_state.num_chunks = 0
if "youtube_url" not in st.session_state:
    st.session_state.youtube_url = ""

# Header
st.markdown(
    """
<div class="main-header">
    <h1>🎥 YouTube RAG Chatbot</h1>
    <p>Ask questions about any YouTube video with grounded AI answers</p>
</div>
""",
    unsafe_allow_html=True,
)

# Sidebar
with st.sidebar:
    st.markdown("## Video Setup")
    st.markdown("---")

    youtube_url = st.text_input(
        "YouTube URL",
        placeholder="https://www.youtube.com/watch?v=...",
    )
    process_btn = st.button("Process Video", use_container_width=True, type="primary")

    if process_btn and youtube_url:
        with st.spinner("Processing video transcript..."):
            try:
                resp = requests.post(
                    f"{API_BASE_URL}/process-video",
                    json={"youtube_url": youtube_url},
                    timeout=PROCESS_TIMEOUT_SECONDS,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    st.session_state.video_id = data["video_id"]
                    st.session_state.video_processed = True
                    st.session_state.num_chunks = data["num_chunks"]
                    st.session_state.youtube_url = youtube_url
                    st.session_state.chat_history = []
                    st.success(data["message"])
                else:
                    detail = resp.json().get("detail", "Unknown error")
                    st.error(detail)
            except requests.exceptions.ConnectionError:
                st.error(
                    "Cannot connect to backend. Start FastAPI with: "
                    "uvicorn backend.main:app --reload --port 8000"
                )
            except Exception as exc:
                st.error(f"Error: {exc}")
    elif process_btn:
        st.warning("Please enter a YouTube URL first.")

    st.markdown("---")
    st.markdown(f"Backend: `{API_BASE_URL}`")

    if st.session_state.video_processed:
        st.markdown(f"Video ID: `{st.session_state.video_id}`")
        st.markdown(f"Chunks: `{st.session_state.num_chunks}`")
        st.markdown('<span class="badge-success">Ready</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="badge-info">No video processed</span>', unsafe_allow_html=True)

    st.markdown("---")
    if st.button("Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

    st.markdown("---")
    st.markdown(
        "### How to Use\n"
        "1. Paste a YouTube URL\n"
        "2. Click **Process Video**\n"
        "3. Ask questions"
    )

# Main chat area
if not st.session_state.video_processed:
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("### Step 1\nPaste a YouTube URL in the sidebar")
    with col2:
        st.markdown("### Step 2\nClick **Process Video** to extract transcript")
    with col3:
        st.markdown("### Step 3\nAsk any question about the video")
else:
    for msg in st.session_state.chat_history:
        avatar = "👤" if msg["role"] == "user" else "🤖"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and msg.get("sources"):
                with st.expander("Source Chunks"):
                    for i, chunk in enumerate(msg["sources"], 1):
                        text = chunk.get("text", "") if isinstance(chunk, dict) else chunk
                        start_time = chunk.get("start_time", 0.0) if isinstance(chunk, dict) else 0.0
                        formatted_time = format_timestamp(start_time)
                        yt_link = make_youtube_link(st.session_state.video_id, start_time)

                        st.markdown(f"**Chunk {i}:** [⏱️ Jump to {formatted_time}]({yt_link})")
                        st.text(text[:300])
                        st.markdown("---")

    user_q = st.chat_input("Ask a question about the video...")
    if user_q:
        with st.chat_message("user", avatar="👤"):
            st.markdown(user_q)
        st.session_state.chat_history.append({"role": "user", "content": user_q})

        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("Thinking..."):
                try:
                    resp = requests.post(
                        f"{API_BASE_URL}/chat",
                        json={
                            "video_id": st.session_state.video_id,
                            "question": user_q,
                        },
                        timeout=CHAT_TIMEOUT_SECONDS,
                    )
                    if resp.status_code == 200:
                        data = resp.json()
                        st.markdown(data["answer"])

                        sources = data.get("source_chunks", [])
                        if sources:
                            with st.expander("Source Chunks"):
                                for i, chunk in enumerate(sources, 1):
                                    text = chunk.get("text", "") if isinstance(chunk, dict) else chunk
                                    start_time = chunk.get("start_time", 0.0) if isinstance(chunk, dict) else 0.0
                                    formatted_time = format_timestamp(start_time)
                                    yt_link = make_youtube_link(st.session_state.video_id, start_time)

                                    st.markdown(f"**Chunk {i}:** [⏱️ Jump to {formatted_time}]({yt_link})")
                                    st.text(text[:300])
                                    st.markdown("---")

                        st.session_state.chat_history.append(
                            {
                                "role": "assistant",
                                "content": data["answer"],
                                "sources": sources,
                            }
                        )
                    elif resp.status_code == 404:
                        st.error(
                            "This video is not indexed yet. Process the video first, then ask questions."
                        )
                    else:
                        detail = resp.json().get("detail", "Error")
                        st.error(detail)
                except requests.exceptions.ConnectionError:
                    st.error("Cannot connect to backend.")
                except Exception as exc:
                    st.error(f"{exc}")

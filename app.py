import os
import streamlit as st
import requests

from ingest import download_repo, extract_files
from chunking import fixed_chunks
from retrieval import VectorRetriever
from generate import answer

st.set_page_config(page_title="RepoMind", page_icon="🧠", layout="wide")

# On Hugging Face / Streamlit Cloud the key comes from secrets; locally from the environment
try:
    if "GEMINI_API_KEY" in st.secrets:
        os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]
except Exception:
    pass


@st.cache_resource(show_spinner=False)
def build_retriever(repo_url: str):
    """Download, chunk and embed a repo. Cached so the same repo isn't re-processed."""
    files = extract_files(download_repo(repo_url))
    if not files:
        raise ValueError("No readable source files were found in this repository.")
    chunks = fixed_chunks(files)
    return VectorRetriever(chunks), len(files), len(chunks)


def show_sources(sources):
    with st.expander(f"Sources ({len(sources)} chunks used)"):
        for s in sources:
            st.markdown(f"**{s['path']}** — lines {s['start_line']}-{s['end_line']} (score {s['score']:.3f})")
            st.code(s["text"])


# ---------- Sidebar: choose a repo ----------
st.sidebar.title("🧠 RepoMind")
st.sidebar.caption("Ask questions about any public GitHub repository.")
repo_url = st.sidebar.text_input("GitHub repo URL", placeholder="https://github.com/pallets/flask")
index_clicked = st.sidebar.button("Index repository", type="primary")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "retriever" not in st.session_state:
    st.session_state.retriever = None

if index_clicked:
    if "github.com/" not in repo_url:
        st.sidebar.error("Please enter a valid GitHub URL (public repositories only).")
    else:
        try:
            with st.spinner("Downloading and indexing... (large repos take a minute)"):
                retriever, n_files, n_chunks = build_retriever(repo_url.strip())
            st.session_state.retriever = retriever
            st.session_state.repo = repo_url.strip()
            st.session_state.messages = []
            st.sidebar.success(f"Indexed {n_files} files into {n_chunks} chunks.")
        except requests.HTTPError:
            st.sidebar.error("Repository not found, or it is private. Only public repos work.")
        except Exception as e:
            st.sidebar.error(f"Could not index this repository: {str(e)[:200]}")

# ---------- Main area: chat ----------
st.title("RepoMind")
st.caption("Retrieval-augmented Q&A over source code, with file and line citations.")

if st.session_state.retriever is None:
    st.info("Paste a public GitHub URL in the sidebar and click **Index repository** to begin.")
else:
    st.write(f"Current repository: `{st.session_state.repo}`")

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
            if m.get("sources"):
                show_sources(m["sources"])

    question = st.chat_input("Ask something, e.g. 'Where is authentication handled?'")
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Searching the code and writing an answer..."):
                sources = st.session_state.retriever.search(question, k=5)
                reply = answer(question, sources)
            st.markdown(reply)
            show_sources(sources)
        st.session_state.messages.append({"role": "assistant", "content": reply, "sources": sources})
import os
import streamlit as st
import requests

from ingest import download_repo, extract_files
from chunking import fixed_chunks
from chunking_ast import ast_chunks
from hybrid import HybridRetriever
from generate import answer
from grounding import check_citations

st.set_page_config(page_title="RepoMind", page_icon="🧠", layout="wide")

# On Streamlit Cloud the key comes from secrets; locally from the environment
try:
    if "GEMINI_API_KEY" in st.secrets:
        os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]
except Exception:
    pass

CHUNK_MODES = ["AST-aware (recommended)", "Fixed-size (baseline)"]
RETRIEVAL_MODES = ["Hybrid (BM25 + vector)", "Vector only", "BM25 only"]


@st.cache_resource(show_spinner=False)
def build_retriever(repo_url: str, chunk_mode: str):
    """Download, chunk and index a repo. Cached per (repo, chunking mode)."""
    files = extract_files(download_repo(repo_url))
    if not files:
        raise ValueError("No readable source files were found in this repository.")
    chunks = ast_chunks(files) if chunk_mode == CHUNK_MODES[0] else fixed_chunks(files)
    return HybridRetriever(chunks), len(files), len(chunks)


def retrieve(retriever, question, mode, k=5):
    if mode == RETRIEVAL_MODES[0]:
        return retriever.search(question, k=k)
    if mode == RETRIEVAL_MODES[1]:
        return retriever.vector_search(question, k=k)
    return retriever.bm25_search(question, k=k)


def _set_pending_question(question: str):
    st.session_state.pending_question = question


def suggest_questions(chunks, n=4):
    """Build up to n deterministic starter questions from indexed chunks without LLM calls."""
    if n <= 0:
        return []
    suggestions = ["How do I install and run this project?"]
    if n == 1 or not chunks:
        return suggestions

    has_symbols = any(c.get("symbol") for c in chunks)
    seen_files, seen_questions = set(), set(suggestions)

    if has_symbols:
        candidates = []
        for c in chunks:
            path = c["path"]
            sym = c.get("symbol", "")
            if not path.endswith(".py") or path.startswith("tests/") or "/test" in path:
                continue
            if sym.startswith("class "):
                raw_name = sym[len("class "):].strip()
                fmt = "What does the {name} class do?"
            elif sym.startswith("def "):
                raw_name = sym[len("def "):].strip()
                fmt = "How does {name} work?"
            else:
                continue
            parts = raw_name.split(".")
            if any(p.startswith("_") for p in parts) or "__init__" in parts:
                continue
            question = fmt.format(name=parts[-1])
            candidates.append((-len(c["text"]), path, c.get("start_line", 0), sym, question))

        candidates.sort()
        for _, path, _, _, question in candidates:
            if path in seen_files or question in seen_questions:
                continue
            seen_files.add(path)
            seen_questions.add(question)
            suggestions.append(question)
            if len(suggestions) >= n:
                break
    else:
        by_file = {}
        for c in chunks:
            path = c["path"]
            if not path.endswith(".py") or path.startswith("tests/") or "/test" in path:
                continue
            if path not in by_file or len(c["text"]) > by_file[path]:
                by_file[path] = len(c["text"])
        if not by_file:
            for c in chunks:
                path = c["path"]
                if path.startswith("tests/") or "/test" in path:
                    continue
                if path not in by_file or len(c["text"]) > by_file[path]:
                    by_file[path] = len(c["text"])

        for path, _ in sorted(by_file.items(), key=lambda item: (-item[1], item[0])):
            filename = path.rsplit("/", 1)[-1]
            if filename == "__init__.py":
                continue
            question = f"What does {filename} do?"
            if question in seen_questions:
                continue
            seen_questions.add(question)
            suggestions.append(question)
            if len(suggestions) >= n:
                break

    return suggestions


def show_sources(sources):
    with st.expander(f"Sources ({len(sources)} chunks used)"):
        for s in sources:
            sym = f" [{s['symbol']}]" if s.get("symbol") else ""
            st.markdown(f"**{s['path']}** lines {s['start_line']}-{s['end_line']}{sym} (score {s['score']:.3f})")
            st.code(s["text"])


def show_grounding(cites):
    if not cites:
        st.caption("No file:line citations found in this answer.")
        return
    ok = sum(c["verified"] for c in cites)
    if ok == len(cites):
        st.success(f"✅ All {ok} citations verified against the retrieved chunks")
    else:
        bad = ", ".join(f"{c['path']}:{c['start']}-{c['end']}" for c in cites if not c["verified"])
        st.warning(f"⚠️ {ok}/{len(cites)} citations verified. Not found in retrieved chunks: {bad}")


# ---------- Sidebar ----------
st.sidebar.title("🧠 RepoMind")
st.sidebar.caption("Ask questions about any public GitHub repository.")
repo_url = st.sidebar.text_input("GitHub repo URL", placeholder="https://github.com/pallets/flask")
chunk_mode = st.sidebar.radio("Chunking (applied when indexing)", CHUNK_MODES)
index_clicked = st.sidebar.button("Index repository", type="primary")
retrieval_mode = st.sidebar.radio("Retrieval (applied per question)", RETRIEVAL_MODES)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "retriever" not in st.session_state:
    st.session_state.retriever = None
if "pending_question" not in st.session_state:
    st.session_state.pending_question = None

if index_clicked:
    if "github.com/" not in repo_url:
        st.sidebar.error("Please enter a valid GitHub URL (public repositories only).")
    else:
        try:
            with st.spinner("Downloading and indexing... (large repos take a minute or more)"):
                retriever, n_files, n_chunks = build_retriever(repo_url.strip(), chunk_mode)
            st.session_state.retriever = retriever
            st.session_state.repo = repo_url.strip()
            st.session_state.messages = []
            st.session_state.pending_question = None
            st.sidebar.success(f"Indexed {n_files} files into {n_chunks} chunks ({chunk_mode.split(' ')[0]}).")
        except requests.HTTPError:
            st.sidebar.error("Repository not found, or it is private. Only public repos work.")
        except Exception as e:
            st.sidebar.error(f"Could not index this repository: {str(e)[:200]}")

# ---------- Main area ----------
st.title("RepoMind")
st.caption("Hybrid retrieval-augmented Q&A over source code, with verified file and line citations.")

if st.session_state.retriever is None:
    st.info("Paste a public GitHub URL in the sidebar and click **Index repository** to begin.")
else:
    st.write(f"Current repository: `{st.session_state.repo}`")

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
            if m.get("cites") is not None:
                show_grounding(m["cites"])
            if m.get("sources"):
                show_sources(m["sources"])

    suggestions_slot = st.empty()
    if not st.session_state.messages and not st.session_state.pending_question:
        suggestions = suggest_questions(st.session_state.retriever.chunks)
        with suggestions_slot.container():
            cols = st.columns(len(suggestions))
            for i, (col, s) in enumerate(zip(cols, suggestions)):
                col.button(
                    s,
                    key=f"suggest_{i}",
                    width="stretch",
                    on_click=_set_pending_question,
                    args=(s,),
                )

    typed_question = st.chat_input("Ask something, e.g. 'Where is the application context pushed?'")
    question = st.session_state.pending_question or typed_question
    st.session_state.pending_question = None
    if question:
        suggestions_slot.empty()
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Searching the code and writing an answer..."):
                sources = retrieve(st.session_state.retriever, question, retrieval_mode, k=5)
                if sources:
                    reply = answer(question, sources)
                else:
                    reply = "No relevant code was found for this question."
                cites = check_citations(reply, sources)
            st.markdown(reply)
            show_grounding(cites)
            if sources:
                show_sources(sources)
        st.session_state.messages.append(
            {"role": "assistant", "content": reply, "sources": sources, "cites": cites})
import os
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from google import genai

# Models are tried in order. The fast, low-cost Flash-Lite model goes first because
# gemini-4-hydrogen is new and is often busy on the free tier; it is kept as a fallback.
PRIMARY_MODEL = os.environ.get("GEMINI_MODEL", "models/gemini-3.5-flash-lite")
FALLBACK_MODEL = "models/gemini-4-hydrogen"
ATTEMPTS = [PRIMARY_MODEL, PRIMARY_MODEL, FALLBACK_MODEL]  # two tries on the fast model, one on the other
ATTEMPT_TIMEOUT = 12  # seconds to wait for Gemini per attempt before moving on

SYSTEM_RULES = """You are RepoMind, an assistant that answers questions about a GitHub repository.
Rules:
1. Answer ONLY using the code/context snippets provided below.
2. After each claim, cite the source as [path:start-end], copying the path and line range of the snippet it came from.
3. If the snippets do not contain enough information, reply exactly: "Not found in the retrieved repository context."
4. Do not invent files, functions or line numbers. Be concise and clear."""


def build_context(chunks):
    """Label every chunk with its file path and line range so the model can cite it."""
    parts = []
    for c in chunks:
        parts.append(f"[{c['path']}:{c['start_line']}-{c['end_line']}]\n{c['text']}")
    return "\n\n---\n\n".join(parts)


def _config(model):
    cfg = {"max_output_tokens": 3000}
    if "hydrogen" in model:
        cfg["thinking_level"] = "low"  # only set for the model known to accept it
    return cfg


def answer(question, chunks):
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return "Error: GEMINI_API_KEY is not set."

    prompt = f"{SYSTEM_RULES}\n\nCONTEXT:\n{build_context(chunks)}\n\nQUESTION: {question}\n\nANSWER:"
    client = genai.Client(api_key=api_key)
    interaction = None
    last_msg = ""

    for n, model in enumerate(ATTEMPTS, start=1):
        pool = ThreadPoolExecutor(max_workers=1)
        started = time.time()
        try:
            future = pool.submit(
                lambda m=model: client.interactions.create(model=m, input=prompt, generation_config=_config(m))
            )
            interaction = future.result(timeout=ATTEMPT_TIMEOUT)
            pool.shutdown(wait=False)
            print(f"[RepoMind] Gemini answered in {time.time() - started:.1f}s (attempt {n}, model {model})", flush=True)
            break
        except FutureTimeout:
            pool.shutdown(wait=False)
            last_msg = f"timed out after {ATTEMPT_TIMEOUT}s"
            print(f"[RepoMind] Gemini attempt {n} ({model}) {last_msg}", flush=True)
        except Exception as e:
            pool.shutdown(wait=False)
            last_msg = str(e)
            print(f"[RepoMind] Gemini attempt {n} ({model}) failed: {last_msg[:120]}", flush=True)
            if n < len(ATTEMPTS):
                time.sleep(1)

    if interaction is None:
        low = last_msg.lower()
        if "timed out" in low:
            return "The AI service is taking too long to respond right now. Please try again in a minute."
        if any(t in low for t in ("429", "quota", "rate limit", "503", "unavailable", "high demand", "overloaded")):
            return "The AI service is busy or the free quota is used up. Please try again in a minute."
        return f"Error while calling Gemini: {last_msg[:200]}"

    text = (interaction.output_text or "").strip()
    if not text:
        return "The model returned no text (status: %s). Please try again." % interaction.status
    return text


if __name__ == "__main__":
    from ingest import download_repo, extract_files
    from chunking import fixed_chunks
    from retrieval import VectorRetriever

    files = extract_files(download_repo("https://github.com/pallets/flask"))
    retriever = VectorRetriever(fixed_chunks(files))

    q = "Where is the application context pushed?"
    top = retriever.search(q, k=5)
    print("Q:", q)
    print("-" * 60)
    print(answer(q, top))
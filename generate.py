import os
from google import genai

MODEL = "models/gemini-4-hydrogen"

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


def answer(question, chunks):
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return "Error: GEMINI_API_KEY is not set."

    prompt = f"{SYSTEM_RULES}\n\nCONTEXT:\n{build_context(chunks)}\n\nQUESTION: {question}\n\nANSWER:"
    try:
        client = genai.Client(api_key=api_key)
        interaction = client.interactions.create(
            model=MODEL,
            input=prompt,
            generation_config={"max_output_tokens": 3000, "thinking_level": "low"},
        )
    except Exception as e:
        msg = str(e)
        if "429" in msg or "quota" in msg.lower() or "rate" in msg.lower():
            return "The AI service is busy or the free quota is used up. Please try again in a minute."
        return f"Error while calling Gemini: {msg[:200]}"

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
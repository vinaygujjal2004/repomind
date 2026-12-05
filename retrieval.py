import os
import hashlib
import numpy as np
import faiss
from fastembed import TextEmbedding

MODEL_NAME = "BAAI/bge-small-en-v1.5"
_model = None


def get_model():
    """Load the embedding model once (it downloads on first use)."""
    global _model
    if _model is None:
        _model = TextEmbedding(model_name=MODEL_NAME)
    return _model


class VectorRetriever:
    def __init__(self, chunks, cache_dir=".cache"):
        self.chunks = chunks
        # Put the file path and symbol name (function/class) in the text,
        # so filenames and function names also help the search
        texts = [f"{c['path']} {c.get('symbol', '')}\n{c['text']}" for c in chunks]

        # Cache key = hash of all chunk texts, so a changed repo gets a new cache
        key = hashlib.md5("".join(texts).encode("utf-8")).hexdigest()
        cache_path = os.path.join(cache_dir, key + ".npy")

        if os.path.exists(cache_path):
            print("Loading cached embeddings...")
            vecs = np.load(cache_path)
        else:
            model = get_model()
            out = []
            for i in range(0, len(texts), 64):
                out.extend(model.embed(texts[i:i + 64]))
                print(f"  embedded {min(i + 64, len(texts))}/{len(texts)}", flush=True)
            vecs = np.array(out, dtype="float32")
            os.makedirs(cache_dir, exist_ok=True)
            np.save(cache_path, vecs)

        faiss.normalize_L2(vecs)                    # so dot product = cosine similarity
        self.index = faiss.IndexFlatIP(vecs.shape[1])
        self.index.add(vecs)

    def search(self, query, k=5):
        q = np.array(list(get_model().query_embed(query)), dtype="float32")
        faiss.normalize_L2(q)
        scores, ids = self.index.search(q, k)
        results = []
        for score, i in zip(scores[0], ids[0]):
            if i == -1:
                continue
            r = dict(self.chunks[i])
            r["score"] = float(score)
            results.append(r)
        return results


if __name__ == "__main__":
    from ingest import download_repo, extract_files
    from chunking import fixed_chunks

    files = extract_files(download_repo("https://github.com/pallets/flask"))
    chunks = fixed_chunks(files)
    print("Embedding", len(chunks), "chunks...")
    retriever = VectorRetriever(chunks)

    for q in ["How does Flask handle routing?", "Where is the application context pushed?"]:
        print("=" * 60)
        print("Q:", q)
        for r in retriever.search(q, k=3):
            print(f"  {r['score']:.3f}  {r['path']} lines {r['start_line']}-{r['end_line']}")
            print("   ", r["text"][:120].replace("\n", " "))
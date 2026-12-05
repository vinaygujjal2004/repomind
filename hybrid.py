import re
import numpy as np
from rank_bm25 import BM25Okapi
from retrieval import VectorRetriever


def tokenize(text):
    """Code-aware tokens: split snake_case and camelCase, lowercase."""
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    return [t.lower() for t in re.findall(r"[A-Za-z0-9]+", text.replace("_", " "))]


def key(c):
    return (c["path"], c["start_line"], c["end_line"])


class HybridRetriever:
    def __init__(self, chunks):
        self.chunks = chunks
        self.vector = VectorRetriever(chunks)
        docs = [tokenize(f"{c['path']} {c.get('symbol', '')} {c['text']}") for c in chunks]
        self.bm25 = BM25Okapi(docs)

    def bm25_search(self, query, k=5):
        scores = self.bm25.get_scores(tokenize(query))
        top = np.argsort(scores)[::-1][:k]
        out = []
        for i in top:
            if scores[i] <= 0:
                continue
            r = dict(self.chunks[i])
            r["score"] = float(scores[i])
            out.append(r)
        return out

    def vector_search(self, query, k=5):
        return self.vector.search(query, k=k)

    def search(self, query, k=5, pool=20, rrf_k=60):
        """Hybrid: fuse the top-`pool` lists from vector and BM25 with RRF."""
        fused, info = {}, {}
        for name, results in (("vec", self.vector.search(query, k=pool)),
                              ("bm25", self.bm25_search(query, k=pool))):
            for rank, r in enumerate(results, start=1):
                kk = key(r)
                fused[kk] = fused.get(kk, 0.0) + 1.0 / (rrf_k + rank)
                info.setdefault(kk, {"chunk": r, "vec_rank": None, "bm25_rank": None})
                info[kk][name + "_rank"] = rank
        ranked = sorted(fused, key=fused.get, reverse=True)[:k]
        out = []
        for kk in ranked:
            r = dict(info[kk]["chunk"])
            r["score"] = fused[kk]
            r["vec_rank"] = info[kk]["vec_rank"]
            r["bm25_rank"] = info[kk]["bm25_rank"]
            out.append(r)
        return out


if __name__ == "__main__":
    from ingest import download_repo, extract_files
    from chunking_ast import ast_chunks

    files = extract_files(download_repo("https://github.com/pallets/flask"))
    h = HybridRetriever(ast_chunks(files))

    for q in ["How does Flask handle routing?", "Where is the application context pushed?"]:
        print("=" * 70)
        print("Q:", q)
        for name, fn in (("VECTOR", h.vector_search), ("BM25", h.bm25_search), ("HYBRID", h.search)):
            print(f"-- {name}")
            for r in fn(q, k=3):
                print(f"   {r['score']:.3f}  {r['path']} {r['start_line']}-{r['end_line']}  [{r.get('symbol', '-')}]")
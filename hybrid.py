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


def _is_test_path(path):
    """Return True if path is under tests/ or is a test_* file."""
    return path.startswith("tests/") or "/tests/" in path or "/test_" in path


def _postprocess(results, k, dedupe_symbols=False, deprioritize_tests=False):
    """Apply optional symbol dedupe and test deprioritization, then return top k."""
    if dedupe_symbols:
        # Keep only the highest-ranked chunk per (path, symbol); preserve original line ranges
        seen, deduped = set(), []
        for r in results:
            sym_key = (r["path"], r.get("symbol", ""))
            if sym_key not in seen:
                seen.add(sym_key)
                deduped.append(r)
        results = deduped
    if deprioritize_tests:
        # Stable-partition so test chunks come after non-test chunks without deleting any
        non_tests = [r for r in results if not _is_test_path(r["path"])]
        tests = [r for r in results if _is_test_path(r["path"])]
        results = non_tests + tests
    return results[:k]


class HybridRetriever:
    def __init__(self, chunks):
        self.chunks = chunks
        self.vector = VectorRetriever(chunks)
        docs = [tokenize(f"{c['path']} {c.get('symbol', '')} {c['text']}") for c in chunks]
        self.bm25 = BM25Okapi(docs)

    def bm25_search(self, query, k=5, dedupe_symbols=False, deprioritize_tests=False):
        scores = self.bm25.get_scores(tokenize(query))
        # Fetch a larger candidate pool (k*4) so post-processing can backfill freed slots
        top = np.argsort(scores)[::-1][:k * 4]
        out = []
        for i in top:
            if scores[i] <= 0:
                continue
            r = dict(self.chunks[i])
            r["score"] = float(scores[i])
            out.append(r)
        # Apply optional symbol dedupe and test deprioritization, then take top k
        return _postprocess(out, k, dedupe_symbols=dedupe_symbols, deprioritize_tests=deprioritize_tests)

    def vector_search(self, query, k=5, dedupe_symbols=False, deprioritize_tests=False):
        # Fetch k*4 candidates before post-processing, then return top k
        results = self.vector.search(query, k=k * 4)
        return _postprocess(results, k, dedupe_symbols=dedupe_symbols, deprioritize_tests=deprioritize_tests)

    def search(self, query, k=5, pool=20, rrf_k=60, dedupe_symbols=False, deprioritize_tests=False):
        """Hybrid: fuse the top-`pool` lists from vector and BM25 with RRF."""
        # Ensure the per-retriever pool covers at least k*4 when post-processing is enabled
        cand_pool = max(pool, k * 4) if (dedupe_symbols or deprioritize_tests) else pool
        fused, info = {}, {}
        for name, results in (("vec", self.vector.search(query, k=cand_pool)),
                              ("bm25", self.bm25_search(query, k=cand_pool))):
            for rank, r in enumerate(results, start=1):
                kk = key(r)
                fused[kk] = fused.get(kk, 0.0) + 1.0 / (rrf_k + rank)
                info.setdefault(kk, {"chunk": r, "vec_rank": None, "bm25_rank": None})
                info[kk][name + "_rank"] = rank
        # Take a larger candidate pool (k*4) of fused results before post-processing
        ranked = sorted(fused, key=fused.get, reverse=True)[:k * 4]
        out = []
        for kk in ranked:
            r = dict(info[kk]["chunk"])
            r["score"] = fused[kk]
            r["vec_rank"] = info[kk]["vec_rank"]
            r["bm25_rank"] = info[kk]["bm25_rank"]
            out.append(r)
        # Apply optional symbol dedupe and test deprioritization, then return top k
        return _postprocess(out, k, dedupe_symbols=dedupe_symbols, deprioritize_tests=deprioritize_tests)


if __name__ == "__main__":
    from ingest import download_repo, extract_files
    from chunking_ast import ast_chunks

    files = extract_files(download_repo("https://github.com/pallets/flask"))
    h = HybridRetriever(ast_chunks(files))

    q1 = "How does Flask turn the return value of a view into a response object?"
    print("=" * 70)
    print("Q:", q1)
    for flag in (False, True):
        print(f"-- HYBRID (dedupe_symbols={flag})")
        for r in h.search(q1, k=5, dedupe_symbols=flag):
            print(f"   {r['score']:.4f}  {r['path']} {r['start_line']}-{r['end_line']}  [{r.get('symbol', '-')}]")

    q2 = "How does the test client send requests to the app?"
    print("=" * 70)
    print("Q:", q2)
    for flag in (False, True):
        print(f"-- HYBRID (deprioritize_tests={flag})")
        for r in h.search(q2, k=5, deprioritize_tests=flag):
            print(f"   {r['score']:.4f}  {r['path']} {r['start_line']}-{r['end_line']}  [{r.get('symbol', '-')}]")
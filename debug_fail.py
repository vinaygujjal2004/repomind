from ingest import download_repo, extract_files
from chunking_ast import ast_chunks
from hybrid import HybridRetriever

files = extract_files(download_repo("https://github.com/pallets/flask"))
h = HybridRetriever(ast_chunks(files))
qs = ["How does the test client send requests to the app?",
      "How does Flask turn the return value of a view into a response object?"]
for q in qs:
    print("=" * 70)
    print("Q:", q)
    for name, fn in (("VECTOR", h.vector_search), ("BM25", h.bm25_search), ("HYBRID", h.search)):
        print("--", name)
        for r in fn(q, 5):
            print("  ", r["path"], r["start_line"], r["end_line"], r.get("symbol", "-"))
from ingest import download_repo, extract_files
from chunking import fixed_chunks
from hybrid import HybridRetriever

files = extract_files(download_repo("https://github.com/psf/requests"))
chunks = fixed_chunks(files)
print("chunks from structures.py:", sum(c["path"].endswith("structures.py") for c in chunks))
h = HybridRetriever(chunks)
for q in ["How is a URL tidied up and my query parameters added to it before the request goes out?",
          "How can I read a header without worrying whether it was written as Content-Type or content-type?"]:
    print("=" * 60)
    print("Q:", q)
    for r in h.vector_search(q, 8):
        print("  ", r["path"], r["start_line"], r["end_line"])
def fixed_chunks(files, size=800, overlap=100):
    """Split each file into fixed-size character chunks with overlap.
    Each chunk keeps its file path and line range for citations."""
    chunks = []
    step = size - overlap
    for f in files:
        text = f["text"]
        if not text.strip():
            continue
        for start in range(0, len(text), step):
            piece = text[start:start + size]
            if not piece.strip():
                continue
            start_line = text.count("\n", 0, start) + 1
            end_line = start_line + piece.count("\n")
            chunks.append({
                "text": piece,
                "path": f["path"],
                "start_line": start_line,
                "end_line": end_line,
            })
            if start + size >= len(text):
                break
    return chunks


if __name__ == "__main__":
    from ingest import download_repo, extract_files

    files = extract_files(download_repo("https://github.com/pallets/flask"))
    chunks = fixed_chunks(files)
    print(len(files), "files ->", len(chunks), "chunks")
    for c in chunks[:3]:
        print("-" * 40)
        print(c["path"], "lines", c["start_line"], "-", c["end_line"])
        print(c["text"][:200])
import ast
from chunking import fixed_chunks

MAX_CHARS = 1500


def _make(path, lines, start, end, symbol):
    return {"text": "\n".join(lines[start - 1:end]), "path": path,
            "start_line": start, "end_line": end, "symbol": symbol}


def _split_long(path, lines, start, end, symbol):
    """Split an oversized block into pieces of at most MAX_CHARS, on line boundaries."""
    out, cur_start, size = [], start, 0
    for ln in range(start, end + 1):
        size += len(lines[ln - 1]) + 1
        if size > MAX_CHARS and ln > cur_start:
            out.append(_make(path, lines, cur_start, ln - 1, symbol))
            cur_start, size = ln, len(lines[ln - 1]) + 1
    out.append(_make(path, lines, cur_start, end, symbol))
    return out


def _python_chunks(f):
    """One chunk per function/class (big classes are split per method)."""
    path, text = f["path"], f["text"]
    lines = text.split("\n")
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return None                      # caller falls back to fixed chunks

    chunks, covered = [], set()

    def add(start, end, symbol):
        if end < start or not "\n".join(lines[start - 1:end]).strip():
            return
        chunks.extend(_split_long(path, lines, start, end, symbol))
        covered.update(range(start, end + 1))

    def first_line(node):
        return min([node.lineno] + [d.lineno for d in node.decorator_list])

    def visit(node, prefix=""):
        start, end = first_line(node), node.end_lineno
        name = prefix + node.name
        is_class = isinstance(node, ast.ClassDef)
        size = sum(len(l) + 1 for l in lines[start - 1:end])
        if is_class and size > MAX_CHARS:
            methods = [c for c in node.body
                       if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef))]
            if methods:
                add(start, min(first_line(m) for m in methods) - 1, f"class {name}")
                for m in methods:
                    visit(m, prefix=name + ".")
                return
        add(start, end, ("class " if is_class else "def ") + name)

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            visit(node)

    # imports, constants and comments that no function/class covered
    run = None
    for ln in range(1, len(lines) + 2):
        free = ln <= len(lines) and ln not in covered
        if free and run is None:
            run = ln
        if not free and run is not None:
            add(run, ln - 1, "module-level code")
            run = None

    chunks.sort(key=lambda c: c["start_line"])
    return chunks


def ast_chunks(files):
    """AST chunking for .py files, fixed chunking for everything else."""
    out = []
    for f in files:
        if f["path"].endswith(".py"):
            c = _python_chunks(f)
            if c is not None:
                out.extend(c)
                continue
        out.extend(fixed_chunks([f]))
    return out


if __name__ == "__main__":
    from ingest import download_repo, extract_files
    from retrieval import VectorRetriever

    files = extract_files(download_repo("https://github.com/pallets/flask"))
    fixed, ast_c = fixed_chunks(files), ast_chunks(files)
    print(len(fixed), "fixed chunks vs", len(ast_c), "AST chunks")

    retriever = VectorRetriever(ast_c)
    for q in ["How does Flask handle routing?", "Where is the application context pushed?"]:
        print("=" * 60)
        print("Q:", q)
        for r in retriever.search(q, k=3):
            print(f"  {r['score']:.3f}  {r['path']} lines {r['start_line']}-{r['end_line']}  [{r.get('symbol', '-')}]")
"""RepoMind retrieval evaluation: Recall@5 and MRR for chunking x retrieval setups."""
import csv
from ingest import download_repo, extract_files
from chunking import fixed_chunks
from chunking_ast import ast_chunks
from hybrid import HybridRetriever

REPO = "https://github.com/pallets/flask"
K = 5

# (question, [files that contain the answer])
# Ground truth was verified by keyword search of the repository (verify_truth.py).
# Do not change questions or paths after seeing results.
QUESTIONS = [
    ("How is the request context popped after a request finishes?",
     ["src/flask/ctx.py", "src/flask/app.py"]),
    ("Where are HTTP error handlers looked up and called when an exception happens?",
     ["src/flask/app.py", "src/flask/sansio/app.py"]),
    ("How is a URL rule registered for a view function?",
     ["src/flask/sansio/app.py", "src/flask/sansio/scaffold.py", "src/flask/sansio/blueprints.py"]),
    ("How is the session cookie saved onto the response?",
     ["src/flask/sessions.py"]),
    ("How does the config object load values from a Python file or environment variables?",
     ["src/flask/config.py"]),
    ("How does Flask render a template with the request context variables?",
     ["src/flask/templating.py", "src/flask/app.py"]),
    ("How are blueprints registered on an application?",
     ["src/flask/sansio/blueprints.py", "src/flask/sansio/app.py"]),
    ("How does Flask turn the return value of a view into a response object?",
     ["src/flask/app.py"]),
    ("How does the flask run command find the application to load?",
     ["src/flask/cli.py"]),
    ("How does the test client send requests to the app?",
     ["src/flask/testing.py"]),
    ("How is JSON serialized for responses?",
     ["src/flask/json/__init__.py", "src/flask/json/provider.py"]),
    ("How is a URL built for an endpoint?",
     ["src/flask/helpers.py", "src/flask/app.py"]),
    ("How are files sent to the client from a directory?",
     ["src/flask/helpers.py"]),
    ("How are flash messages stored and retrieved?",
     ["src/flask/helpers.py"]),
    ("How are class-based views converted into view functions?",
     ["src/flask/views.py"]),
]


def rank_of_first_hit(results, truth):
    for i, r in enumerate(results, start=1):
        if r["path"] in truth:
            return i
    return None


def score(search_fn):
    ranks = [rank_of_first_hit(search_fn(q, K), set(t)) for q, t in QUESTIONS]
    n = len(ranks)
    recall = sum(r is not None for r in ranks) / n
    mrr = sum(1.0 / r for r in ranks if r) / n
    return recall, mrr, ranks


if __name__ == "__main__":
    files = extract_files(download_repo(REPO))
    existing = {f["path"] for f in files}

    bad = False
    for q, truth in QUESTIONS:
        for p in truth:
            if p not in existing:
                print("WARNING: path not found in indexed repo:", p, "| question:", q)
                bad = True
    if bad:
        print("\nFix the paths above, then run again.")
        raise SystemExit

    print(f"{len(QUESTIONS)} questions, {len(files)} files. Building indexes...")
    fixed = HybridRetriever(fixed_chunks(files))
    ast_r = HybridRetriever(ast_chunks(files))

    setups = [
        ("Fixed + Vector", fixed.vector_search),
        ("Fixed + BM25", fixed.bm25_search),
        ("Fixed + Hybrid", fixed.search),
        ("AST + Vector", ast_r.vector_search),
        ("AST + BM25", ast_r.bm25_search),
        ("AST + Hybrid", ast_r.search),
    ]

    rows, all_ranks = [], {}
    for name, fn in setups:
        recall, mrr, ranks = score(fn)
        rows.append((name, recall, mrr))
        all_ranks[name] = ranks

    table = ["| Setup | Recall@5 | MRR |", "|---|---|---|"]
    table += [f"| {n} | {r:.2f} | {m:.3f} |" for n, r, m in rows]
    print("\n" + "\n".join(table))

    with open("results.md", "w", encoding="utf-8") as f:
        f.write("\n".join(table) + "\n")
    with open("per_question.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["question"] + [n for n, _ in setups])
        for i, (q, _) in enumerate(QUESTIONS):
            w.writerow([q] + [all_ranks[n][i] or "-" for n, _ in setups])
    print("\nSaved results.md and per_question.csv")
"""RepoMind retrieval evaluation for any repo JSON spec."""
import csv
import inspect
import json
import sys
from ingest import download_repo, extract_files
from chunking import fixed_chunks
from chunking_ast import ast_chunks
from hybrid import HybridRetriever

K = 5


def repo_slug(repo_url: str) -> str:
    return repo_url.strip().rstrip("/").removesuffix(".git").split("/")[-1]


def rank_of_first_hit(results, truth):
    for i, r in enumerate(results, start=1):
        if r["path"] in truth:
            return i
    return None


def score(search_fn, questions):
    ranks = [rank_of_first_hit(search_fn(q, K), set(t)) for q, t in questions]
    n = len(ranks)
    recall = sum(r is not None for r in ranks) / n
    mrr = sum(1.0 / r for r in ranks if r) / n
    return recall, mrr, ranks


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python evaluate_repo.py <questions.json>")
        raise SystemExit(1)

    with open(sys.argv[1], "r", encoding="utf-8") as f:
        spec = json.load(f)

    repo_url = spec["repo"]
    questions = [(item["q"], item["files"]) for item in spec["questions"]]
    if not questions:
        print("WARNING: no questions found in JSON spec.")
        raise SystemExit(1)

    name = repo_slug(repo_url)
    results_path = f"results_{name}.md"
    csv_path = f"per_question_{name}.csv"

    files = extract_files(download_repo(repo_url))
    existing = {f["path"] for f in files}

    bad = False
    for q, truth in questions:
        for p in truth:
            if p not in existing:
                print("WARNING: path not found in indexed repo:", p, "| question:", q)
                bad = True
    if bad:
        print("\nFix the paths above, then run again.")
        raise SystemExit(1)

    print(f"{len(questions)} questions, {len(files)} files ({name}). Building indexes...")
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

    search_params = inspect.signature(ast_r.search).parameters
    if "dedupe_symbols" in search_params and "deprioritize_tests" in search_params:
        setups.extend([
            ("AST + Hybrid (dedupe)",
             lambda q, k: ast_r.search(q, k, dedupe_symbols=True)),
            ("AST + Hybrid (dedupe + deprioritize_tests)",
             lambda q, k: ast_r.search(q, k, dedupe_symbols=True, deprioritize_tests=True)),
        ])
    else:
        print("NOTE: HybridRetriever.search is missing dedupe_symbols/deprioritize_tests; skipping those two setups.")

    rows, all_ranks = [], {}
    for setup_name, fn in setups:
        recall, mrr, ranks = score(fn, questions)
        rows.append((setup_name, recall, mrr))
        all_ranks[setup_name] = ranks

    table = ["| Setup | Recall@5 | MRR |", "|---|---|---|"]
    table += [f"| {n} | {r:.2f} | {m:.3f} |" for n, r, m in rows]
    print("\n" + "\n".join(table))

    with open(results_path, "w", encoding="utf-8") as f:
        f.write("\n".join(table) + "\n")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["question"] + [n for n, _ in setups])
        for i, (q, _) in enumerate(questions):
            w.writerow([q] + [all_ranks[n][i] or "-" for n, _ in setups])
    print(f"\nSaved {results_path} and {csv_path}")


if __name__ == "__main__":
    main()

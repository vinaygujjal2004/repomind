"""Verify ground-truth file lists and keywords for any repo JSON spec."""
import json
import sys
from ingest import download_repo, extract_files


def repo_slug(repo_url: str) -> str:
    return repo_url.strip().rstrip("/").removesuffix(".git").split("/")[-1]


def count_matches(text: str, keywords: list[str]) -> tuple[int, dict[str, int]]:
    breakdown = {}
    total = 0
    for kw in keywords:
        cnt = text.count(kw)
        if cnt > 0:
            breakdown[kw] = cnt
            total += cnt
    return total, breakdown


def format_breakdown(breakdown: dict[str, int]) -> str:
    if not breakdown:
        return "-"
    return ", ".join(f"`{kw}`: {cnt}" for kw, cnt in breakdown.items())


def is_ignored_addition(path: str) -> bool:
    return path.startswith(("tests/", "docs/")) or "/tests/" in path or "/docs/" in path


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python verify_repo.py <questions.json>")
        raise SystemExit(1)

    with open(sys.argv[1], "r", encoding="utf-8") as f:
        spec = json.load(f)

    repo_url = spec["repo"]
    questions = spec["questions"]
    name = repo_slug(repo_url)
    out_path = f"verify_{name}.md"

    files = extract_files(download_repo(repo_url))
    file_map = {f["path"]: f["text"] for f in files}

    lines = [
        f"# Verification Report: {name}",
        "",
        f"Repository: {repo_url} ({len(files)} indexed files)",
        "",
    ]

    for idx, item in enumerate(questions, start=1):
        q = item["q"]
        listed_files = item.get("files", [])
        keywords = item.get("keywords", [])
        listed_set = set(listed_files)

        matches_by_path: dict[str, tuple[int, dict[str, int]]] = {}
        for f in files:
            total, breakdown = count_matches(f["text"], keywords)
            if total > 0:
                matches_by_path[f["path"]] = (total, breakdown)

        lines.append(f"## Q{idx}: {q}")
        lines.append(f"Keywords: {', '.join(f'`{kw}`' for kw in keywords)}")
        lines.append("")
        lines.append("| Category | File | Status | Matches | Breakdown |")
        lines.append("| --- | --- | --- | ---: | --- |")

        for path in listed_files:
            if path in matches_by_path:
                total, breakdown = matches_by_path[path]
                lines.append(f"| Listed | `{path}` | OK | {total} | {format_breakdown(breakdown)} |")
            else:
                status = "MISSING (not indexed)" if path not in file_map else "MISSING"
                lines.append(f"| Listed | `{path}` | {status} | 0 | - |")

        additions = [
            (path, total, breakdown)
            for path, (total, breakdown) in matches_by_path.items()
            if path not in listed_set and not is_ignored_addition(path)
        ]
        additions.sort(key=lambda x: (-x[1], x[0]))

        for path, total, breakdown in additions[:5]:
            lines.append(
                f"| Possible addition | `{path}` | UNLISTED | {total} | {format_breakdown(breakdown)} |"
            )

        lines.append("")

    report = "\n".join(lines)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(report)

    print(report)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()

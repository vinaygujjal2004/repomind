from ingest import download_repo, extract_files

REPO_URL = "https://github.com/pallets/flask"

ITEMS = [
    (1, ["src/flask/ctx.py", "src/flask/app.py"], ["def pop", "ctx.pop("]),
    (2, ["src/flask/app.py", "src/flask/sansio/app.py"], ["handle_user_exception", "_find_error_handler"]),
    (3, ["src/flask/sansio/app.py", "src/flask/sansio/scaffold.py"], ["def add_url_rule", "def route"]),
    (4, ["src/flask/sessions.py"], ["def save_session", "set_cookie"]),
    (5, ["src/flask/config.py"], ["from_pyfile", "from_envvar", "from_prefixed_env"]),
    (6, ["src/flask/templating.py"], ["def render_template", "update_template_context"]),
    (7, ["src/flask/blueprints.py", "src/flask/sansio/blueprints.py"], ["def register", "register_blueprint"]),
    (8, ["src/flask/app.py"], ["def make_response"]),
    (9, ["src/flask/cli.py"], ["locate_app", "find_best_app"]),
    (10, ["src/flask/testing.py"], ["class FlaskClient"]),
    (11, ["src/flask/json/__init__.py", "src/flask/json/provider.py"], ["def dumps", "def response"]),
    (12, ["src/flask/helpers.py", "src/flask/app.py"], ["def url_for"]),
    (13, ["src/flask/helpers.py"], ["def send_from_directory"]),
    (14, ["src/flask/helpers.py"], ["def flash", "get_flashed_messages"]),
    (15, ["src/flask/views.py"], ["def as_view"]),
]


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


def main() -> None:
    zip_bytes = download_repo(REPO_URL)
    files = extract_files(zip_bytes)
    file_map = {f["path"]: f["text"] for f in files}

    lines = [
        "# Verification Report",
        "",
        f"Repository: {REPO_URL} ({len(files)} indexed files)",
        "",
    ]

    for num, listed_files, keywords in ITEMS:
        listed_set = set(listed_files)
        matches_by_path: dict[str, tuple[int, dict[str, int]]] = {}
        for f in files:
            total, breakdown = count_matches(f["text"], keywords)
            if total > 0:
                matches_by_path[f["path"]] = (total, breakdown)

        lines.append(f"## Item {num}")
        lines.append(f"Keywords: {', '.join(f'`{kw}`' for kw in keywords)}")
        lines.append("")
        lines.append("| Category | File | Status | Matches | Breakdown |")
        lines.append("| --- | --- | --- | ---: | --- |")

        for path in listed_files:
            if path in matches_by_path:
                total, breakdown = matches_by_path[path]
                lines.append(f"| Listed | `{path}` | OK | {total} | {format_breakdown(breakdown)} |")
            else:
                note = "MISSING (not indexed)" if path not in file_map else "MISSING"
                lines.append(f"| Listed | `{path}` | {note} | 0 | - |")

        possible_additions = [
            (path, total, breakdown)
            for path, (total, breakdown) in matches_by_path.items()
            if path not in listed_set and not path.startswith(("tests/", "docs/"))
        ]
        possible_additions.sort(key=lambda x: (-x[1], x[0]))

        for path, total, breakdown in possible_additions[:5]:
            lines.append(
                f"| Possible addition | `{path}` | UNLISTED | {total} | {format_breakdown(breakdown)} |"
            )

        lines.append("")

    report = "\n".join(lines)
    with open("verify_report.md", "w", encoding="utf-8") as out:
        out.write(report)

    print(report)


if __name__ == "__main__":
    main()

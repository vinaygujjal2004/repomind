import re

# matches citations like src/flask/ctx.py:414-436
CITE = re.compile(r"([\w./\-]+\.\w+):(\d+)-(\d+)")


def check_citations(answer, chunks):
    """Return a list of {path, start, end, verified} for every distinct citation."""
    cites, seen = [], set()
    for m in CITE.finditer(answer):
        path, s, e = m.group(1), int(m.group(2)), int(m.group(3))
        if (path, s, e) in seen:
            continue
        seen.add((path, s, e))
        ok = any(c["path"] == path and c["start_line"] <= s and e <= c["end_line"]
                 for c in chunks)
        cites.append({"path": path, "start": s, "end": e, "verified": ok})
    return cites


if __name__ == "__main__":
    demo_chunks = [{"path": "src/flask/ctx.py", "start_line": 414, "end_line": 436}]
    demo = "Pushed in [src/flask/ctx.py:414-436] and also [src/flask/fake.py:1-10]."
    for c in check_citations(demo, demo_chunks):
        print(c)
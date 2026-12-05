import io
import zipfile
import requests

ALLOWED_EXT = {".py", ".js", ".ts", ".java", ".md", ".txt", ".json", ".yaml", ".yml", ".html", ".css"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", "__pycache__", "venv", ".venv"}
MAX_FILE_BYTES = 200_000
MAX_FILES = 300


def download_repo(url: str) -> bytes:
    """Download a public GitHub repo as a ZIP (no git install needed)."""
    url = url.strip().rstrip("/").removesuffix(".git")
    user, repo = url.split("github.com/")[-1].split("/")[:2]
    zip_url = f"https://github.com/{user}/{repo}/archive/HEAD.zip"
    r = requests.get(zip_url, timeout=30)
    r.raise_for_status()
    return r.content


def extract_files(zip_bytes: bytes) -> list[dict]:
    """Return [{'path': ..., 'text': ...}] for useful source/doc files only."""
    files = []
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        for info in z.infolist():
            if info.is_dir():
                continue
            path = info.filename.split("/", 1)[-1]  # drop the top-level folder
            if any(part in SKIP_DIRS for part in path.split("/")):
                continue
            ext = "." + path.rsplit(".", 1)[-1].lower() if "." in path else ""
            if ext not in ALLOWED_EXT or info.file_size > MAX_FILE_BYTES:
                continue
            text = z.read(info).decode("utf-8", errors="ignore")
            files.append({"path": path, "text": text})
            if len(files) >= MAX_FILES:
                break
    return files


if __name__ == "__main__":
    data = download_repo("https://github.com/pallets/flask")
    files = extract_files(data)
    print(len(files), "files")
    for f in files[:5]:
        print(f["path"], len(f["text"]))
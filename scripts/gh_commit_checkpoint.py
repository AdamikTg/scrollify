"""Create a clean Git checkpoint commit on AdamikTg/scrollify:main via GitHub REST API.

Excludes secrets (.env), user database (scrollify.db), backups/, caches, and heavy build dirs.
Usage:
    python scripts/gh_commit_checkpoint.py "Checkpoint message"
"""

from __future__ import annotations

import base64
import hashlib
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(r"d:\Загрузки\scrollify google")
REPO = "AdamikTg/scrollify"
BRANCH = "main"

SKIP_DIRS = {
    "backups",
    "__pycache__",
    "node_modules",
    ".pytest_cache",
    ".venv",
    "venv",
    "video-studio",
    ".git",
    "tts_cache",
}
SKIP_FILES = {".env", "scrollify.db", "scrollify.db-journal", "scrollify.db-wal", "scrollify.db-shm"}


def gh_token() -> str:
    return subprocess.check_output(["gh", "auth", "token"], text=True).strip()


def gh_api(method: str, path: str, token: str, payload: dict | None = None):
    url = f"https://api.github.com{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "Scrollify-Checkpoint",
            "Content-Type": "application/json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=35) as resp:
                raw = resp.read().decode("utf-8")
                return resp.status, (json.loads(raw) if raw else {})
        except urllib.error.HTTPError as exc:
            return exc.code, {"error": exc.read().decode("utf-8", errors="ignore")}
        except (urllib.error.URLError, TimeoutError, OSError):
            if attempt == 3:
                raise
            time.sleep(2.0)


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode("utf-8") + data).hexdigest()


def main() -> None:
    msg = " ".join(sys.argv[1:]).strip() or "Scrollify checkpoint commit"
    token = gh_token()

    code, ref_data = gh_api("GET", f"/repos/{REPO}/git/ref/heads/{BRANCH}", token)
    if code != 200:
        raise SystemExit(f"Failed reading branch {BRANCH}: {code} {ref_data}")
    parent_sha = ref_data["object"]["sha"]

    code, commit_data = gh_api("GET", f"/repos/{REPO}/git/commits/{parent_sha}", token)
    base_tree_sha = commit_data["tree"]["sha"]
    code, tree_data = gh_api("GET", f"/repos/{REPO}/git/trees/{base_tree_sha}?recursive=1", token)
    existing = {t["path"]: t["sha"] for t in tree_data.get("tree", []) if t["type"] == "blob"}

    tree_entries = []
    uploaded = 0
    reused = 0
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.name in SKIP_FILES or p.suffix in {".pyc", ".pyo", ".log"}:
            continue
        rel = p.relative_to(ROOT).as_posix()
        raw = p.read_bytes()
        sha = git_blob_sha(raw)
        if existing.get(rel) == sha:
            reused += 1
            tree_entries.append({"path": rel, "mode": "100644", "type": "blob", "sha": sha})
        else:
            b64 = base64.b64encode(raw).decode("ascii")
            c_code, c_res = gh_api(
                "POST",
                f"/repos/{REPO}/git/blobs",
                token,
                {"content": b64, "encoding": "base64"},
            )
            if c_code not in (200, 201):
                raise SystemExit(f"Blob upload failed for {rel}: {c_code} {c_res}")
            uploaded += 1
            tree_entries.append({"path": rel, "mode": "100644", "type": "blob", "sha": c_res["sha"]})

    # Full clean tree (removes deleted files from repo automatically)
    t_code, t_res = gh_api("POST", f"/repos/{REPO}/git/trees", token, {"tree": tree_entries})
    if t_code not in (200, 201):
        raise SystemExit(f"Tree creation failed: {t_code} {t_res}")

    cm_code, cm_res = gh_api(
        "POST",
        f"/repos/{REPO}/git/commits",
        token,
        {"message": msg, "tree": t_res["sha"], "parents": [parent_sha]},
    )
    if cm_code not in (200, 201):
        raise SystemExit(f"Commit failed: {cm_code} {cm_res}")

    u_code, u_res = gh_api(
        "PATCH",
        f"/repos/{REPO}/git/refs/heads/{BRANCH}",
        token,
        {"sha": cm_res["sha"], "force": False},
    )
    if u_code != 200:
        raise SystemExit(f"Ref update failed: {u_code} {u_res}")

    print(f"Checkpoint committed to {REPO}:{BRANCH} -> {cm_res['sha'][:8]} ({uploaded} uploaded, {reused} reused): {msg}")


if __name__ == "__main__":
    main()

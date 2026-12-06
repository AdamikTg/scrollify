"""
Build & Deploy Scrollify Mini App static frontend + assets to GitHub Pages via GitHub REST API (gh CLI auth).

Works cleanly even without `git.exe` installed on Windows:
1. Packages `frontend/` + `assets/` into a clean static Pages tree (`./css/`, `./js/`, `./assets/`),
   rewriting `/static/` -> `./` and `/assets/` -> `./assets/`, injecting `pages_config.js` so
   GitHub Pages connects to the live HTTPS backend (overrideable anytime with `?api=https://...`).
2. Creates public repo `AdamikTg/scrollify` (or reuses existing) via `gh`.
3. Uploads files as Git blobs -> creates tree -> creates commit -> updates `gh-pages` branch -> enables GitHub Pages!
"""
from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(r"d:\Загрузки\scrollify google")
STAGE = Path(r"C:\Users\Adam\.gemini\antigravity\brain\93c93760-2c73-4c81-ab23-95a7b2d3dff9\scratch\gh_pages_dist")
REPO_OWNER = "AdamikTg"
REPO_NAME = "scrollify"
BRANCH = "gh-pages"


def get_gh_token() -> str:
    return subprocess.check_output(["gh", "auth", "token"], text=True).strip()


def read_env_webapp_url() -> str:
    import sys
    if len(sys.argv) > 1 and sys.argv[1].startswith("https://"):
        return sys.argv[1].strip().rstrip("/")
    env_file = ROOT / ".env"
    if not env_file.exists():
        return ""
    for line in env_file.read_text(encoding="utf-8").splitlines():
        if line.startswith("WEBAPP_URL="):
            val = line.split("=", 1)[1].strip()
            if "?api=" in val:
                return val.split("?api=", 1)[1].split("&", 1)[0].strip().rstrip("/")
            if val.startswith("https://") and "github.io" not in val:
                return val.rstrip("/")
    return ""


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
            "User-Agent": "Scrollify-Deployer",
            "Content-Type": "application/json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read().decode("utf-8")
                return resp.status, (json.loads(raw) if raw else {})
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="ignore")
            return exc.code, {"error": body}
        except (urllib.error.URLError, TimeoutError, OSError):
            if attempt == 2:
                raise
            import time
            time.sleep(1.5)


def build_pages_bundle(api_base: str) -> Path:
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True, exist_ok=True)

    # Copy frontend files to root of Pages bundle
    shutil.copytree(ROOT / "frontend", STAGE, dirs_exist_ok=True)
    # Copy assets to ./assets (skip unused Remotion preview videos & raw brandkit sheet to keep Pages lean)
    def _ignore_heavy(_dir: str, names: list[str]) -> set[str]:
        return {n for n in names if n.endswith(".mp4") or n == "brandkit_board.png"}

    shutil.copytree(ROOT / "assets", STAGE / "assets", dirs_exist_ok=True, ignore=_ignore_heavy)
    # Jekyll bypass so files with underscores or assets load fast
    (STAGE / ".nojekyll").write_text("", encoding="utf-8")

    # Inject runtime Pages configuration (sets default API URL & asset prefix for /scrollify/ subpath)
    import re
    import time
    bust = int(time.time())

    pages_cfg = (
        f'window.__SCROLLIFY_API_BASE__ = {json.dumps(api_base)};\n'
        f'window.__SCROLLIFY_ASSET_PREFIX__ = "./";\n'
    )
    (STAGE / "js" / "pages_config.js").write_text(pages_cfg, encoding="utf-8")
    (STAGE / "js" / "pages_config.json").write_text(
        json.dumps({"api_base": api_base, "updated_at": bust}, ensure_ascii=False),
        encoding="utf-8",
    )

    # Patch HTML/CSS/JS paths so everything loads cleanly under https://<user>.github.io/<repo>/
    # and bust Telegram WebView's aggressive ES module cache on every deploy!
    for p in list(STAGE.rglob("*.html")) + list(STAGE.rglob("*.css")) + list(STAGE.rglob("*.js")):
        txt = p.read_text(encoding="utf-8")
        new = (
            txt.replace('"/static/', '"./')
               .replace("'/static/", "'./")
               .replace('"/assets/', '"./assets/')
               .replace("'/assets/", "'./assets/")
               .replace('`/assets/', '`./assets/')
        )
        if p.suffix == ".js" and p.name != "pages_config.js":
            new = re.sub(r'(from\s+["\'])(\.\.?/[^"\']+\.js)(["\'])', rf"\1\2?v={bust}\3", new)
            new = re.sub(r'(import\(\s*["\'])(\.\.?/[^"\']+\.js)(["\']\s*\))', rf"\1\2?v={bust}\3", new)
        if p.name == "index.html":
            new = new.replace(
                '<script type="module" src="./js/app.js',
                f'<script src="./js/pages_config.js?v={bust}"></script>\n  <script type="module" src="./js/app.js',
            )
            new = re.sub(r'(\.js\?v=)\d+', rf"\g<1>{bust}", new)
            new = re.sub(r'(\.css\?v=)\d+', rf"\g<1>{bust}", new)
        if new != txt:
            p.write_text(new, encoding="utf-8")

    return STAGE


def ensure_repo(token: str) -> None:
    code, _ = gh_api("GET", f"/repos/{REPO_OWNER}/{REPO_NAME}", token)
    if code == 404:
        code2, data2 = gh_api(
            "POST",
            "/user/repos",
            token,
            {
                "name": REPO_NAME,
                "description": "Scrollify — Educational Language Learning Telegram Mini App",
                "private": False,
                "auto_init": True,
            },
        )
        if code2 not in (200, 201):
            raise RuntimeError(f"Failed creating repo: {code2} {data2}")
        print(f"Created GitHub repository {REPO_OWNER}/{REPO_NAME}")
    else:
        print(f"Repository {REPO_OWNER}/{REPO_NAME} already exists")


def git_blob_sha(data: bytes) -> str:
    import hashlib
    header = f"blob {len(data)}\0".encode("utf-8")
    return hashlib.sha1(header + data).hexdigest()


def push_folder_as_branch(folder: Path, token: str, branch: str = BRANCH) -> str:
    files = sorted(p for p in folder.rglob("*") if p.is_file())
    code_ref, ref_data = gh_api("GET", f"/repos/{REPO_OWNER}/{REPO_NAME}/git/ref/heads/{branch}", token)
    parents = [ref_data["object"]["sha"]] if code_ref == 200 and "object" in ref_data else []

    existing_shas: dict[str, str] = {}
    if parents:
        code_c0, c0 = gh_api("GET", f"/repos/{REPO_OWNER}/{REPO_NAME}/git/commits/{parents[0]}", token)
        if code_c0 == 200 and "tree" in c0:
            code_t0, t0 = gh_api("GET", f"/repos/{REPO_OWNER}/{REPO_NAME}/git/trees/{c0['tree']['sha']}?recursive=1", token)
            if code_t0 == 200:
                existing_shas = {it["path"]: it["sha"] for it in t0.get("tree", []) if it.get("type") == "blob"}

    tree_entries = []
    uploaded = 0
    for p in files:
        rel = p.relative_to(folder).as_posix()
        raw = p.read_bytes()
        local_sha = git_blob_sha(raw)
        if existing_shas.get(rel) == local_sha:
            tree_entries.append({"path": rel, "mode": "100644", "type": "blob", "sha": local_sha})
            continue
        b64 = base64.b64encode(raw).decode("ascii")
        code, blob = gh_api(
            "POST",
            f"/repos/{REPO_OWNER}/{REPO_NAME}/git/blobs",
            token,
            {"content": b64, "encoding": "base64"},
        )
        if code not in (200, 201):
            raise RuntimeError(f"Blob upload failed for {rel}: {code} {blob}")
        uploaded += 1
        tree_entries.append(
            {"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]}
        )
    print(f"Uploaded {uploaded} changed blobs (reused {len(files) - uploaded} unchanged) to {REPO_OWNER}/{REPO_NAME}:{branch}")

    code_t, tree = gh_api(
        "POST",
        f"/repos/{REPO_OWNER}/{REPO_NAME}/git/trees",
        token,
        {"tree": tree_entries},
    )
    if code_t not in (200, 201):
        raise RuntimeError(f"Tree creation failed: {code_t} {tree}")

    code_c, commit = gh_api(
        "POST",
        f"/repos/{REPO_OWNER}/{REPO_NAME}/git/commits",
        token,
        {
            "message": "Deploy Scrollify Mini App to GitHub Pages",
            "tree": tree["sha"],
            "parents": parents,
        },
    )
    if code_c not in (200, 201):
        raise RuntimeError(f"Commit failed: {code_c} {commit}")

    if parents:
        code_u, _ = gh_api(
            "PATCH",
            f"/repos/{REPO_OWNER}/{REPO_NAME}/git/refs/heads/{branch}",
            token,
            {"sha": commit["sha"], "force": True},
        )
    else:
        code_u, _ = gh_api(
            "POST",
            f"/repos/{REPO_OWNER}/{REPO_NAME}/git/refs",
            token,
            {"ref": f"refs/heads/{branch}", "sha": commit["sha"]},
        )
    if code_u not in (200, 201):
        raise RuntimeError(f"Ref update failed: {code_u}")
    print(f"Committed {commit['sha'][:8]} to {branch}")

    # Enable / update GitHub Pages pointing to gh-pages /
    code_p, pdata = gh_api("GET", f"/repos/{REPO_OWNER}/{REPO_NAME}/pages", token)
    if code_p == 404:
        code_en, edata = gh_api(
            "POST",
            f"/repos/{REPO_OWNER}/{REPO_NAME}/pages",
            token,
            {"source": {"branch": branch, "path": "/"}},
        )
        print("Pages create:", code_en, edata.get("html_url"))
        return edata.get("html_url") or f"https://{REPO_OWNER.lower()}.github.io/{REPO_NAME}/"
    else:
        gh_api(
            "PUT",
            f"/repos/{REPO_OWNER}/{REPO_NAME}/pages",
            token,
            {"source": {"branch": branch, "path": "/"}},
        )
        return pdata.get("html_url") or f"https://{REPO_OWNER.lower()}.github.io/{REPO_NAME}/"


def main():
    token = get_gh_token()
    api_base = read_env_webapp_url()
    print("Configured live API base for Pages:", api_base or "(relative / ?api=...)")
    bundle = build_pages_bundle(api_base)
    ensure_repo(token)
    pages_url = push_folder_as_branch(bundle, token, BRANCH)
    print("LIVE GITHUB PAGES URL:", pages_url)


if __name__ == "__main__":
    main()

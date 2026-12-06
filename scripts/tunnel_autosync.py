"""Keep Scrollify's local HTTPS tunnel alive and auto-sync GitHub Pages config on domain rotation.

Runs an SSH tunnel via localhost.run (`127.0.0.1:8000`), watches stdout for every newly issued
`https://<id>.lhr.life` URL, verifies `/api/health` over HTTPS, and immediately updates
`js/pages_config.js` + `js/pages_config.json` on `AdamikTg/scrollify:gh-pages` so Telegram
Mini App clients always discover the active backend URL without manual redeploys.
"""
from __future__ import annotations

import base64
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from deploy_gh_pages import BRANCH, REPO_NAME, REPO_OWNER, get_gh_token, gh_api  # noqa: E402

URL_RE = re.compile(r"https://[a-z0-9-]+\.(?:lhr\.life|app\.lhr\.life)")


def verify_tunnel(url: str) -> bool:
    for _ in range(3):
        try:
            req = urllib.request.Request(
                f"{url}/api/health",
                headers={"Origin": "https://adamiktg.github.io"},
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(1.0)
    return False


def fast_update_pages_config(api_base: str) -> str:
    token = get_gh_token()
    code_ref, ref_data = gh_api("GET", f"/repos/{REPO_OWNER}/{REPO_NAME}/git/ref/heads/{BRANCH}", token)
    if code_ref != 200:
        raise RuntimeError(f"Could not read gh-pages ref: {code_ref} {ref_data}")
    parent_sha = ref_data["object"]["sha"]
    code_c0, c0 = gh_api("GET", f"/repos/{REPO_OWNER}/{REPO_NAME}/git/commits/{parent_sha}", token)
    if code_c0 != 200:
        raise RuntimeError(f"Could not read gh-pages commit: {code_c0} {c0}")
    base_tree_sha = c0["tree"]["sha"]

    bust = int(time.time())
    files = {
        "js/pages_config.js": (
            f'window.__SCROLLIFY_API_BASE__ = {json.dumps(api_base)};\n'
            f'window.__SCROLLIFY_ASSET_PREFIX__ = "./";\n'
        ).encode("utf-8"),
        "js/pages_config.json": json.dumps(
            {"api_base": api_base, "updated_at": bust}, ensure_ascii=False
        ).encode("utf-8"),
    }

    tree_entries = []
    for rel, raw in files.items():
        code_b, blob = gh_api(
            "POST",
            f"/repos/{REPO_OWNER}/{REPO_NAME}/git/blobs",
            token,
            {"content": base64.b64encode(raw).decode("ascii"), "encoding": "base64"},
        )
        if code_b not in (200, 201):
            raise RuntimeError(f"Blob upload failed for {rel}: {code_b} {blob}")
        tree_entries.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})

    code_t, tree = gh_api(
        "POST",
        f"/repos/{REPO_OWNER}/{REPO_NAME}/git/trees",
        token,
        {"base_tree": base_tree_sha, "tree": tree_entries},
    )
    if code_t not in (200, 201):
        raise RuntimeError(f"Tree creation failed: {code_t} {tree}")

    code_c, commit = gh_api(
        "POST",
        f"/repos/{REPO_OWNER}/{REPO_NAME}/git/commits",
        token,
        {
            "message": f"Sync live tunnel API base -> {api_base}",
            "tree": tree["sha"],
            "parents": [parent_sha],
        },
    )
    if code_c not in (200, 201):
        raise RuntimeError(f"Commit failed: {code_c} {commit}")

    code_u, _ = gh_api(
        "PATCH",
        f"/repos/{REPO_OWNER}/{REPO_NAME}/git/refs/heads/{BRANCH}",
        token,
        {"sha": commit["sha"], "force": True},
    )
    if code_u not in (200, 201):
        raise RuntimeError(f"Ref update failed: {code_u}")
    return commit["sha"][:8]


def main() -> None:
    last_url = ""
    while True:
        print("[tunnel] Connecting to localhost.run -> 127.0.0.1:8000...", flush=True)
        proc = subprocess.Popen(
            [
                "ssh",
                "-o", "StrictHostKeyChecking=no",
                "-o", "ConnectTimeout=15",
                "-o", "ServerAliveInterval=25",
                "-o", "ServerAliveCountMax=3",
                "-R", "80:127.0.0.1:8000",
                "nokey@localhost.run",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="ignore",
        )
        assert proc.stdout is not None
        for line in proc.stdout:
            m = URL_RE.search(line)
            if m:
                url = m.group(0).rstrip("/")
                if url != last_url:
                    print(f"[tunnel] Detected URL: {url}", flush=True)
                    if verify_tunnel(url):
                        try:
                            sha = fast_update_pages_config(url)
                            last_url = url
                            print(f"[tunnel] Synced gh-pages ({sha}) -> {url}", flush=True)
                        except Exception as exc:
                            print(f"[tunnel] Failed syncing gh-pages: {exc}", flush=True)
                    else:
                        print(f"[tunnel] Health check failed for {url}", flush=True)
        code = proc.wait()
        print(f"[tunnel] SSH exited ({code}), reconnecting in 3s...", flush=True)
        time.sleep(3)


if __name__ == "__main__":
    main()

"""Download the public MoonBoard 2016 data used by the MVP, pinned to one commit and checksummed.

Source: https://github.com/jrchang612/MoonBoardRNN (GradeNet, Duh & Chang, arXiv:2102.01788),
licence file: Apache-2.0. The route data in ``raw_data/moonGen_scrape_2016_final`` was scraped
from moonboard.com by the authors with https://github.com/gestalt-howard/moonGen. We do not
redistribute it: every user downloads it from the original public repository.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from climbvision.config import RAW_DIR, ensure_dirs

SOURCE_REPO = "jrchang612/MoonBoardRNN"
SOURCE_COMMIT = "f25af6dd163c247e8bc150e612ac232618502031"
BASE_URL = f"https://raw.githubusercontent.com/{SOURCE_REPO}/{SOURCE_COMMIT}/"

# local name -> (path in the source repo, sha256)
FILES: dict[str, tuple[str, str]] = {
    "moonGen_scrape_2016_final": (
        "raw_data/moonGen_scrape_2016_final",
        "19c5322b6d0d446ac63d1291268ff4eb800687dec0df4c3bc63404e3080318ec",
    ),
    "HoldFeature2016.xlsx": (
        "raw_data/HoldFeature2016.xlsx",
        "d59dc8bb42bfd097aff1c3b37a0c1bc1517aead2116fa54b348c537cda3a695f",
    ),
    "HoldFeature2016LeftHand.csv": (
        "raw_data/HoldFeature2016LeftHand.csv",
        "5d7e17bf990e7a76a72f90115cf1a21107fd834afb52e1dcd59b6207eccfd4fc",
    ),
    "HoldFeature2016RightHand.csv": (
        "raw_data/HoldFeature2016RightHand.csv",
        "5ee57e432cc27b329ed05eaf5b1df53a9005040cdd92f1d149b02f73a9abbc05",
    ),
    # GradeNet's own train/dev/test split (also used by PointGrade, arXiv:2609.17770).
    "training_seq_n_12_rmrp0": (
        "preprocessing/training_seq_n_12_rmrp0",
        "e6757e1bdfa1ea24e4917cc6792adb2a4ff3b8b0a27c47637d1d209a3721f8c6",
    ),
    "dev_seq_n_12_rmrp0": (
        "preprocessing/dev_seq_n_12_rmrp0",
        "b3462c2e088634581cf7ad4137f38b09bc623d6cb6eb9d9145348bf847ca7e74",
    ),
    "test_seq_n_12_rmrp0": (
        "preprocessing/test_seq_n_12_rmrp0",
        "cd88e6d2ccc85e26d37441431d2b2dfba3b1e1262dace02262fc67ca3326db0c",
    ),
    # Board picture (used only for visualisation / manual annotation, never committed).
    "moonboard2016Background.jpg": (
        "raw_data/moonboard2016Background.jpg",
        "e3262c76b75e5a6933a3d902da6be222396b12c7fda212424d71975e6f3d37ff",
    ),
}

MANIFEST = RAW_DIR / "download_manifest.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _fetch(url: str, dest: Path, retries: int = 3) -> None:
    tmp = dest.with_suffix(dest.suffix + ".part")
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "climbvision-mvp/0.1"})
            with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
                while chunk := r.read(1 << 20):
                    f.write(chunk)
            tmp.replace(dest)
            return
        except Exception as e:  # noqa: BLE001 - retried and re-raised below
            last_err = e
            time.sleep(2 * attempt)
    raise RuntimeError(f"download failed after {retries} attempts: {url}: {last_err}")


def download(force: bool = False) -> dict:
    """Download every pinned file into data/raw/, verify sha256, write a manifest."""
    ensure_dirs()
    entries = []
    for name, (repo_path, expected) in FILES.items():
        dest = RAW_DIR / name
        url = BASE_URL + repo_path
        if force or not dest.exists() or sha256_file(dest) != expected:
            print(f"[download] {url}")
            _fetch(url, dest)
            time.sleep(0.5)  # be polite to raw.githubusercontent.com
        got = sha256_file(dest)
        if got != expected:
            raise RuntimeError(f"checksum mismatch for {name}: expected {expected}, got {got}")
        entries.append({"file": name, "url": url, "sha256": got, "bytes": dest.stat().st_size})
    previous = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    manifest = {
        "source_repo": f"https://github.com/{SOURCE_REPO}",
        "source_commit": SOURCE_COMMIT,
        "first_downloaded_utc": previous.get("first_downloaded_utc")
        or datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "files": entries,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2))
    print(f"[download] {len(entries)} files verified -> {RAW_DIR}")
    return manifest


if __name__ == "__main__":
    download(force="--force" in sys.argv)

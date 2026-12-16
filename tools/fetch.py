"""Download a file from one of my GitHub repos into tools/.cache (git-ignored).

The raw datasets stay out of this repo; only the small JSON the site needs is committed.
"""
import urllib.request
from pathlib import Path

CACHE = Path(__file__).parent / ".cache"
RAW = "https://raw.githubusercontent.com/dhruvsharma-0713/{repo}/main/{path}"


def fetch(repo, path):
    CACHE.mkdir(exist_ok=True)
    target = CACHE / f"{repo}__{Path(path).name}"
    if not target.exists():
        url = RAW.format(repo=repo, path=urllib.request.quote(path))
        print("downloading", url)
        req = urllib.request.Request(url, headers={"User-Agent": "dhruvii.dev build script"})
        with urllib.request.urlopen(req, timeout=60) as r:
            target.write_bytes(r.read())
    return target

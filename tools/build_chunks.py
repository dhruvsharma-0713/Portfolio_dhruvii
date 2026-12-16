"""Turn the raw caption lines into overlapping text windows for keyword search.

Usage: python tools/build_chunks.py app/data/course_data.json portfolio/data/course_chunks.json
The embeddings in the source file are dropped; search is BM25 over text only.
"""
import json
import sys
from collections import defaultdict

WINDOW = 14   # caption lines per chunk
STEP = 11     # so consecutive chunks share 3 lines


def build(rows):
    by_video = defaultdict(list)
    for r in rows:
        by_video[(r["number"], r["title"])].append(r)

    chunks = []
    for (number, title), lines in sorted(by_video.items()):
        lines.sort(key=lambda r: r["start"])
        for i in range(0, len(lines), STEP):
            win = lines[i:i + WINDOW]
            chunks.append({
                "id": len(chunks),
                "video": number,
                "title": title,
                "start": round(win[0]["start"], 1),
                "end": round(win[-1]["end"], 1),
                "text": " ".join(r["text"].strip() for r in win),
            })
            if i + WINDOW >= len(lines):
                break
    return chunks


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, encoding="utf-8") as f:
        rows = json.load(f)
    out = build(rows)
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    sizes = [len(c["text"]) for c in out]
    print(f"{len(rows)} lines -> {len(out)} chunks, avg {sum(sizes)//len(sizes)} chars")

"""Small BM25 index over the course caption chunks. No dependencies."""
import json
import math
import re
from collections import Counter
from pathlib import Path

DATA = Path(__file__).parent / "data" / "course_chunks.json"

STOPWORDS = set(
    "a an and are as at be by can do does for from how i in is it of on or "
    "s the this to what when where which who why with video explained covers "
    "cover taught find me about explain explains".split()
)
K1, B = 1.5, 0.75


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if w not in STOPWORDS]


class Index:
    def __init__(self, chunks):
        self.chunks = chunks
        self.docs = [Counter(tokenize(c["title"] + " " + c["title"] + " " + c["text"])) for c in chunks]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.avg_len = sum(self.lengths) / max(len(self.lengths), 1)
        df = Counter()
        for d in self.docs:
            df.update(d.keys())
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def search(self, query, k=5):
        m = re.search(r"video\s*#?\s*(\d{1,2})\b", query.lower())
        if m:
            num = m.group(1).zfill(2)
            hits = [c for c in self.chunks if c["video"] == num]
            if hits:
                return [dict(c, score=1.0) for c in hits[:k]]

        terms = tokenize(query)
        scored = []
        for i, doc in enumerate(self.docs):
            s = 0.0
            for t in terms:
                f = doc.get(t)
                if not f:
                    continue
                norm = f * (K1 + 1) / (f + K1 * (1 - B + B * self.lengths[i] / self.avg_len))
                s += self.idf[t] * norm
            if s > 0:
                scored.append((s, i))
        scored.sort(reverse=True)
        return [dict(self.chunks[i], score=round(s, 2)) for s, i in scored[:k]]


def load():
    with open(DATA, encoding="utf-8") as f:
        return Index(json.load(f))

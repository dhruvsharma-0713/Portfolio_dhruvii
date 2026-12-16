"""Answer a question from the retrieved transcript passages via Groq."""
import asyncio
import json
import os
import urllib.error
import urllib.request

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "llama-3.3-70b-versatile"
TIMEOUT = 15

SYSTEM = (
    "You answer questions about a video course using only the transcript "
    "passages you are given. Each passage is labelled with its video number "
    "and a time range. Say which video and timestamp to watch. If the passages "
    "do not answer the question, say so plainly instead of guessing. "
    "Keep it under 120 words."
)


def fmt_time(seconds):
    s = int(seconds)
    return f"{s // 60}:{s % 60:02d}"


def build_prompt(question, hits):
    parts = []
    for h in hits:
        parts.append(
            f"[Video {h['video']} - {h['title']} - {fmt_time(h['start'])} to "
            f"{fmt_time(h['end'])}]\n{h['text']}"
        )
    return "Passages:\n\n" + "\n\n".join(parts) + f"\n\nQuestion: {question}"


def _call_groq(key, question, hits):
    body = json.dumps({
        "model": MODEL,
        "temperature": 0.2,
        "max_tokens": 300,
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": build_prompt(question, hits)},
        ],
    }).encode()
    req = urllib.request.Request(GROQ_URL, data=body, headers={
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "User-Agent": "dhruvii-portfolio/1.0",  # Groq's CDN rejects the default urllib UA
    })
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        data = json.load(resp)
    return data["choices"][0]["message"]["content"].strip()


async def answer(question, hits):
    """Returns the LLM answer, or None if there is no key or the call fails."""
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        return None
    try:
        return await asyncio.to_thread(_call_groq, key, question, hits)
    except (urllib.error.URLError, TimeoutError, KeyError, ValueError, OSError):
        return None

# dhruvii.dev

Personal portfolio, written in Python: Starlette + Jinja2, plain CSS, a little vanilla JS. Deployed on Vercel.

## Run locally

    pip install -r requirements-dev.txt
    uvicorn portfolio.main:app --reload
    pytest

Set `GROQ_API_KEY` to enable the answer model in the demo. Without it the demo still works and shows the matching transcript passages.

## Layout

- `portfolio/content.py` - all the text on the site. Edit this, not the templates.
- `portfolio/search.py` - BM25 keyword search over the course transcript chunks.
- `portfolio/ask.py` - calls Groq (Llama 3.3 70B) with the retrieved passages.
- `portfolio/main.py` - routes, security headers, rate limit.
- `tools/build_chunks.py` - turns caption lines into the chunk file. `tools/make_assets.py` - crops the portrait and draws the link-preview card and favicons. `tools/cv/cv.html` - source of the CV PDF.

## Notes

- The demo uses a transcript of Code With Harry's Sigma Web Development course (videos 1-18) purely as sample data; credit for the content is theirs.
- The rate limiter is in memory, so on Vercel it is per instance.
- `tests/` includes checks that no phone number, job-seeking wording or internal employer details appear on any page.
- Parts of this rewrite were written with Claude Code (see the commit trailers).

import hashlib
import json
from pathlib import Path

from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import FileResponse, JSONResponse, PlainTextResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates

from . import charts
from . import content as C
from .ask import answer, fmt_time
from .demos import cities as cities_demo
from .demos import kv_engine
from .ratelimit import RateLimiter
from .search import load

BASE = Path(__file__).parent
templates = Jinja2Templates(directory=str(BASE / "templates"))
templates.env.filters["pct"] = charts.pct
index = load()
limiter = RateLimiter(limit=8, window=60)
kv_limiter = RateLimiter(limit=60, window=60)
cities_limiter = RateLimiter(limit=6, window=60)

# Pre-built by tools/build_ba_lab.py and tools/build_tata.py.
BA = json.loads((BASE / "data" / "ba_lab.json").read_text(encoding="utf-8"))
TATA = json.loads((BASE / "data" / "tata.json").read_text(encoding="utf-8"))

MAX_QUESTION = 200
MIN_SCORE = 2.0  # below this BM25 score a hit is just noise

CSP = (
    "default-src 'self'; script-src 'self'; style-src 'self'; "
    "img-src 'self' data:; connect-src 'self'; font-src 'self'; "
    "frame-ancestors 'none'; object-src 'none'; base-uri 'self'; form-action 'self'"
)
HEADERS = {
    "Content-Security-Policy": CSP,
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Cross-Origin-Opener-Policy": "same-origin",
}


class SecurityHeaders(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        for k, v in HEADERS.items():
            response.headers[k] = v
        path = request.url.path
        if path.startswith("/static/fonts/"):
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
        elif path.startswith("/static/"):
            response.headers["Cache-Control"] = "public, max-age=86400"
        return response


_versions = {}


def asset(path):
    """/static/... URL with a short content hash, so browsers refetch a file
    as soon as it changes, while still caching it the rest of the time."""
    file = BASE / "static" / path
    key = (path, file.stat().st_mtime_ns)
    if key not in _versions:
        _versions[key] = hashlib.sha1(file.read_bytes()).hexdigest()[:10]
    return f"/static/{path}?v={_versions[key]}"


templates.env.globals["asset"] = asset


def render(request, name, status=200, **ctx):
    ctx.update(c=C, path=request.url.path)
    return templates.TemplateResponse(request, name, ctx, status_code=status)


# Structured data. Google reads this to connect "Dhruvii", "Dhruv Sharma" and the
# profiles in sameAs to one person, and to show the site name in results.
PERSON_ID = C.SITE_URL + "/#person"
WEBSITE_ID = C.SITE_URL + "/#website"


def person():
    return {
        "@type": "Person",
        "@id": PERSON_ID,
        "name": C.NAME,
        "alternateName": C.ALIASES,
        "url": C.SITE_URL + "/",
        "image": C.SITE_URL + "/static/profile-640.jpg",
        "jobTitle": C.JOB_TITLE,
        "description": C.DESCRIPTION,
        "knowsAbout": C.KNOWS_ABOUT,
        "alumniOf": {"@type": "CollegeOrUniversity", "name": C.EDUCATION["school"]},
        "sameAs": list(C.LINKS.values()),
    }


def website():
    return {
        "@type": "WebSite",
        "@id": WEBSITE_ID,
        "url": C.SITE_URL + "/",
        "name": C.HANDLE,
        "alternateName": [C.NAME, "dhruvii.dev", "Dhruvii Dev"],
        "publisher": {"@id": PERSON_ID},
        "inLanguage": "en",
    }


def home_schema():
    return {"@context": "https://schema.org", "@graph": [
        website(),
        person(),
        {
            "@type": "ProfilePage",
            "@id": C.SITE_URL + "/#profile",
            "url": C.SITE_URL + "/",
            "name": C.TITLE,
            "isPartOf": {"@id": WEBSITE_ID},
            "mainEntity": {"@id": PERSON_ID},
            "dateModified": C.LAST_UPDATED,
        },
    ]}


def project_schema(p):
    url = f"{C.SITE_URL}/projects/{p['slug']}"
    return {"@context": "https://schema.org", "@graph": [
        {
            "@type": "SoftwareSourceCode",
            "name": p["title"],
            "description": p["tagline"],
            "url": url,
            "programmingLanguage": p["stack"][0],
            "author": {"@id": PERSON_ID},
            "isPartOf": {"@id": WEBSITE_ID},
            **({"codeRepository": p["repo"]} if p.get("repo") else {}),
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": C.HANDLE, "item": C.SITE_URL + "/"},
                {"@type": "ListItem", "position": 2, "name": "Projects", "item": C.SITE_URL + "/#projects"},
                {"@type": "ListItem", "position": 3, "name": p["title"], "item": url},
            ],
        },
        person(),
    ]}


def home_previews():
    """Data for the animated project cards; every value comes from the real demos."""
    question = "Which video explains the CSS box model?"
    hit = index.search(question, k=1)[0]
    replies, state = [], None
    for command in ("SET visits 41", "INCR visits", "GET visits"):
        _, reply, state = kv_engine.run(command, state)
        replies.append((command, reply))
    return {
        "qa": {"question": question, "video": hit["video"],
               "time": fmt_time(hit["start"]), "title": hit["title"]},
        "kv": replies,
        "ba": charts.preview_curves(BA["model"]["thresholds"]),
        "tata": charts.preview_bars(TATA["features"]["Missed payments"], TATA["base_rate"]),
    }


PREVIEWS = home_previews()


async def home(request):
    return render(request, "index.html", schema=home_schema(), previews=PREVIEWS)


def millions(v):
    return f"{v / 1e6:.1f}M"


def cities_chart(result):
    rows = [(r["city"], r["population"], f"{r['city']}, {r['country']}: {r['population']:,}")
            for r in result["rows"]]
    return charts.hbars(rows, fmt=millions, label_w=120)


def lounge_chart(row):
    rows = [(name, row[key], f"{name}: {charts.pct(row[key])} of passengers in this group")
            for name, key in (("Concorde Room", "concorde"), ("First lounge", "first"), ("Club lounge", "club"))]
    return charts.hbars(rows, vmax=0.5, label_w=120, width=440)


def demo_context(kind):
    """Everything a demo partial needs for its first, server-rendered state."""
    if kind == "ba":
        model = BA["model"]
        at = charts.classify(next(r for r in model["thresholds"] if r["t"] == 0.5))
        roc = charts.roc(model["roc"])
        imp = charts.hbars([(n, v, f"{n}: importance {v:.3f}") for n, v in model["importance"]],
                           fmt=lambda v: f"{v:.3f}", label_w=180, width=460, row_h=30)
        lounges = BA["lounges"]
        return {
            "model": model, "at": at, "roc": roc, "importance": imp,
            "base_rate": model["positives"] / model["test_size"],
            "point": (roc["pad"] + at["fpr"] * roc["inner"], roc["size"] - roc["pad"] - at["tpr"] * roc["inner"]),
            "matrix_js": [[r["tp"], r["fp"], r["fn"], r["tn"]] for r in model["thresholds"]],
            "lounges": [(r, lounge_chart(r)) for r in lounges],
            "regions": sorted({r["region"] for r in lounges}),
            "times": ["Morning", "Afternoon", "Evening", "Night"],
        }
    if kind == "tata":
        base = TATA["base_rate"]
        feats = {}
        for name, groups in TATA["features"].items():
            rows = [(g["group"], g["rate"], f"{g['group']}: {charts.pct(g['rate'])} delinquent ({g['n']} customers)")
                    for g in groups]
            feats[name] = charts.hbars(rows, vmax=0.3, ref=(base, f"all customers {charts.pct(base)}"), label_w=120)
        return {"data": TATA, "features": feats}
    if kind == "cities":
        result = cities_demo.latest()
        return {"result": result, "chart": cities_chart(result)}
    if kind == "kv":
        return {"examples": ["SET city Delhi", "GET city", "SET session abc EX 10", "INCR visits",
                             "MSET a 1 b 2 c 3", "MGET a b c", "KEYS", "DBSIZE", "DELETE a", "FLUSH"]}
    return {}


async def project(request):
    slug = request.path_params["slug"]
    proj = next((p for p in C.PROJECTS if p["slug"] == slug), None)
    if proj is None:
        raise HTTPException(404)
    others = [p for p in C.PROJECTS if p["slug"] != slug and p.get("featured")][:3]
    return render(request, "project.html", project=proj, others=others,
                  demo=demo_context(proj.get("demo_kind")), schema=project_schema(proj))


async def kv(request):
    if not kv_limiter.allow(client_ip(request)):
        return JSONResponse({"error": "Too many commands. Give it a minute."}, 429)
    body = await request.body()
    if len(body) > kv_engine.MAX_STATE_BYTES + 500:
        return JSONResponse({"error": "The store is too big for the demo. Try FLUSH."}, 400)
    try:
        payload = json.loads(body)
        raw, pretty, state = kv_engine.run(payload.get("command"), payload.get("state"))
    except kv_engine.BadInput as e:
        return JSONResponse({"error": str(e)}, 400)
    except (ValueError, AttributeError):
        return JSONResponse({"error": "Send JSON like {\"command\": \"GET key\", \"state\": {}}."}, 400)
    return JSONResponse({"raw": raw, "reply": pretty, "state": state})


async def cities(request):
    fresh = request.query_params.get("fresh") == "1"
    if fresh and not cities_limiter.allow(client_ip(request)):
        return JSONResponse({"error": "That's a lot of runs. Try again in a minute."}, 429)
    result = await run_in_threadpool(cities_demo.get_cities, fresh)
    chart = cities_chart(result)
    return JSONResponse({**result, "chart": chart})


def client_ip(request):
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        return fwd.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


async def ask(request):
    if not limiter.allow(client_ip(request)):
        return JSONResponse({"error": "Too many questions. Try again in a minute."}, 429)
    try:
        body = await request.json()
        question = body["question"]
    except (ValueError, KeyError, TypeError):
        return JSONResponse({"error": "Send JSON like {\"question\": \"...\"}."}, 400)
    if not isinstance(question, str):
        return JSONResponse({"error": "Question must be text."}, 400)
    question = question.strip()
    if len(question) < 3:
        return JSONResponse({"error": "Question is too short."}, 400)
    if len(question) > MAX_QUESTION:
        return JSONResponse({"error": f"Keep it under {MAX_QUESTION} characters."}, 400)

    hits = [h for h in index.search(question, k=5) if h["score"] >= MIN_SCORE or h["score"] == 1.0]
    sources = [{
        "video": h["video"], "title": h["title"],
        "start": fmt_time(h["start"]), "end": fmt_time(h["end"]),
        "snippet": h["text"][:180],
    } for h in hits[:4]]
    if not hits:
        return JSONResponse({
            "mode": "none", "answer": "Nothing in the 18 indexed videos matches that. "
            "They cover HTML and CSS only.", "sources": [],
        })
    text = await answer(question, hits)
    if text is None:
        return JSONResponse({"mode": "search-only", "answer": None, "sources": sources})
    return JSONResponse({"mode": "llm", "answer": text, "sources": sources})


async def robots(request):
    return PlainTextResponse(f"User-agent: *\nAllow: /\nSitemap: {C.SITE_URL}/sitemap.xml\n")


async def sitemap(request):
    urls = [C.SITE_URL + "/"] + [f"{C.SITE_URL}/projects/{p['slug']}" for p in C.PROJECTS]
    body = "".join(f"<url><loc>{u}</loc><lastmod>{C.LAST_UPDATED}</lastmod></url>" for u in urls)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>'
           f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>')
    return Response(xml, media_type="application/xml")


async def google_verify(request):
    return PlainTextResponse("google-site-verification: google2ac596e8b2ba1722.html")


async def favicon(request):
    return FileResponse(BASE / "static" / "favicon.ico", media_type="image/x-icon",
                        headers={"Cache-Control": "public, max-age=604800"})


async def manifest(request):
    return JSONResponse({
        "name": f"{C.NAME} ({C.HANDLE})",
        "short_name": C.HANDLE,
        "start_url": "/",
        "display": "browser",
        "background_color": "#07080d",
        "theme_color": "#07080d",
        "icons": [
            {"src": f"/static/icons/icon-{s}.png", "sizes": f"{s}x{s}", "type": "image/png"}
            for s in (192, 512)
        ],
    }, media_type="application/manifest+json")


async def not_found(request, exc):
    return render(request, "404.html", status=404)


app = Starlette(
    routes=[
        Route("/", home),
        Route("/projects/{slug}", project),
        Route("/api/ask", ask, methods=["POST"]),
        Route("/api/kv", kv, methods=["POST"]),
        Route("/api/cities", cities),
        Route("/robots.txt", robots),
        Route("/sitemap.xml", sitemap),
        Route("/google2ac596e8b2ba1722.html", google_verify),
        Route("/favicon.ico", favicon),
        Route("/site.webmanifest", manifest),
        Mount("/static", StaticFiles(directory=str(BASE / "static")), name="static"),
    ],
    exception_handlers={404: not_found},
)
app.add_middleware(SecurityHeaders)

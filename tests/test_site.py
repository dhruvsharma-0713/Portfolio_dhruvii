import json
import re
from pathlib import Path
import threading
import time
import urllib.error
import urllib.request

import pytest
import uvicorn

from portfolio import ask as ask_mod
from portfolio import main as m
from portfolio.search import load

from portfolio.content import PROJECTS  # noqa: E402

PAGES = ("/",) + tuple(f"/projects/{p['slug']}" for p in PROJECTS) + ("/nowhere",)


@pytest.fixture(scope="module")
def base():
    server = uvicorn.Server(uvicorn.Config(m.app, host="127.0.0.1", port=8765, log_level="error"))
    t = threading.Thread(target=server.run, daemon=True)
    t.start()
    while not server.started:
        time.sleep(0.05)
    yield "http://127.0.0.1:8765"
    server.should_exit = True
    t.join(5)


def get(url):
    try:
        with urllib.request.urlopen(url) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def post(url, payload, ip=None):
    data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
    headers = {"Content-Type": "application/json"}
    if ip:
        headers["X-Forwarded-For"] = ip
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)


def test_home_has_content_without_js(base):
    status, _, body = get(base + "/")
    html = body.decode()
    assert status == 200
    assert "<h1>" in html and "What I'm doing now" in html
    for anchor in ("#now", "#projects", "#about", "#credentials", "#contact"):
        assert anchor in html


def test_no_job_seeking_or_freelance_wording(base):
    for path in PAGES:
        text = re.sub(r"<[^>]+>", " ", get(base + path)[2].decode()).lower()
        for phrase in ("open to", "freelanc", "available for", "hire me", "contracts", "consulting"):
            assert phrase not in text, (path, phrase)


def _private_terms():
    """Names that must never reach the public site. They live in a git-ignored
    file (tests/confidential_terms.txt, one term per line) so they are never
    committed. Without that file only the generic terms below are checked."""
    terms = ["beds", "directors", "trauma"]
    extra = Path(__file__).with_name("confidential_terms.txt")
    if extra.exists():
        terms += [t.strip().lower() for t in extra.read_text().splitlines() if t.strip()]
    return terms


def test_no_confidential_hospital_details(base):
    for path in PAGES:
        text = re.sub(r"<[^>]+>", " ", get(base + path)[2].decode()).lower()
        for word in _private_terms():
            assert not re.search(r"\b" + re.escape(word) + r"\b", text), (path, "private term")


def test_now_section_is_general(base):
    html = get(base + "/")[2].decode()
    assert "Executive Assistant to the CEO" in html
    assert "no healthcare background" in html
    assert not re.search(r"\d+%|\bRs\.?\s?\d|₹|crore|lakh", html)  # no figures


def test_no_phone_or_social_leftovers(base):
    for path in PAGES:
        html = get(base + path)[2].decode().lower()
        assert not re.search(r"(?<![\d.])[6-9]\d{4}[\s-]?\d{5}(?![\d.])", re.sub(r"<[^>]+>", " ", html))  # phone
        assert "tel:" not in html
        assert "wa.me" not in html
        assert "instagram.com" not in html  # no personal profile link (the API may be mentioned)


def test_email_not_plain_in_html(base):
    assert "dhruvii130723@gmail.com" not in get(base + "/")[2].decode()


def test_security_headers(base):
    _, h, _ = get(base + "/")
    h = {k.lower(): v for k, v in h.items()}
    assert "default-src 'self'" in h["content-security-policy"]
    assert h["x-content-type-options"] == "nosniff"
    assert h["x-frame-options"] == "DENY"
    assert "referrer-policy" in h and "permissions-policy" in h


def test_no_inline_scripts_or_styles(base):
    html = get(base + "/")[2].decode()
    for tag in re.findall(r"<script\b[^>]*>", html):
        assert "src=" in tag or "application/ld+json" in tag
    assert "<style" not in html and ' style="' not in html


def test_og_image(base):
    assert 'property="og:image"' in get(base + "/")[2].decode()
    status, _, body = get(base + "/static/og-card.png")
    assert status == 200 and body[:4] == b"\x89PNG"


def test_static_assets_and_cv(base):
    assert get(base + "/static/Dhruv_CV.pdf")[0] == 200
    assert get(base + "/static/certificates/tata-forage.pdf")[0] == 200


def test_project_pages_and_404(base):
    assert get(base + "/projects/ba-booking")[0] == 200
    assert get(base + "/projects/nope")[0] == 404
    assert get(base + "/nowhere")[0] == 404


def test_robots_sitemap_verification(base):
    assert "Sitemap" in get(base + "/robots.txt")[2].decode()
    assert "<loc>" in get(base + "/sitemap.xml")[2].decode()
    assert b"google-site-verification" in get(base + "/google2ac596e8b2ba1722.html")[2]


def _schema(html):
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    assert len(blocks) == 1
    return json.loads(blocks[0])["@graph"]


def test_seo_basics_on_every_page(base):
    for path in PAGES[:-1]:
        html = get(base + path)[2].decode()
        assert html.count("<h1") == 1, path
        assert re.search(r"<title>[^<]*Dhruvii[^<]*</title>", html), path
        assert f'<link rel="canonical" href="https://dhruvii.dev{path}">' in html, path
        desc = re.search(r'<meta name="description" content="([^"]+)"', html).group(1)
        assert 50 < len(desc) <= 170, (path, len(desc))


def test_structured_data_names_the_person(base):
    graph = {item["@type"]: item for item in _schema(get(base + "/")[2].decode())}
    person = graph["Person"]
    assert person["name"] == "Dhruv Sharma"
    assert "Dhruvii" in person["alternateName"]
    assert any("linkedin.com" in u for u in person["sameAs"])
    assert graph["WebSite"]["name"] == "Dhruvii"
    assert graph["ProfilePage"]["mainEntity"]["@id"] == person["@id"]


def test_project_pages_have_breadcrumbs(base):
    types = {i["@type"] for i in _schema(get(base + "/projects/course-qa")[2].decode())}
    assert {"BreadcrumbList", "SoftwareSourceCode", "Person"} <= types


def test_icons_manifest_and_sitemap_dates(base):
    status, headers, body = get(base + "/favicon.ico")
    assert status == 200 and body[:4] == b"\x00\x00\x01\x00"
    manifest = json.loads(get(base + "/site.webmanifest")[2])
    for icon in manifest["icons"]:
        assert get(base + icon["src"])[0] == 200
    assert "<lastmod>" in get(base + "/sitemap.xml")[2].decode()


def test_every_local_asset_on_the_home_page_loads(base):
    html = get(base + "/")[2].decode()
    urls = set(re.findall(r'(?:src|href|srcset)="(/static/[^"]+)"', html))
    assert any("?v=" in u for u in urls)  # cache-busted css/js
    for u in urls:
        assert get(base + u)[0] == 200, u


def test_search_quality():
    ix = load()
    cases = {
        "Which video explains the CSS box model?": "18",
        "How do I make a table in HTML?": "05",
        "What are semantic tags?": "11",
        "Where are CSS selectors taught?": "17",
        "difference between inline and block elements": "08",
        "What is taught in Video #1?": "01",
    }
    for q, video in cases.items():
        assert ix.search(q, 1)[0]["video"] == video, q


def test_search_no_match():
    assert load().search("zzzz qqqq", 3) == []


def test_ask_validation(base):
    assert post(base + "/api/ask", b"not json", ip="9.9.9.1")[0] == 400
    assert post(base + "/api/ask", {"question": 5}, ip="9.9.9.1")[0] == 400
    assert post(base + "/api/ask", {"question": "hi"}, ip="9.9.9.1")[0] == 400
    assert post(base + "/api/ask", {"question": "x" * 201}, ip="9.9.9.1")[0] == 400


def test_ask_search_only_without_key(base, monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    status, data = post(base + "/api/ask", {"question": "What are semantic tags?"}, ip="9.9.9.2")
    assert status == 200 and data["mode"] == "search-only" and data["sources"]


def test_ask_no_match_skips_llm(base):
    status, data = post(base + "/api/ask", {"question": "zzzz qqqq"}, ip="9.9.9.3")
    assert status == 200 and data["mode"] == "none"


def test_ask_with_mocked_groq(base, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test")
    monkeypatch.setattr(ask_mod, "_call_groq", lambda k, q, h: "Watch video 11.")
    _, data = post(base + "/api/ask", {"question": "What are semantic tags?"}, ip="9.9.9.4")
    assert data["mode"] == "llm" and data["answer"] == "Watch video 11."


def test_groq_failure_falls_back(base, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test")

    def boom(*a):
        raise TimeoutError
    monkeypatch.setattr(ask_mod, "_call_groq", boom)
    _, data = post(base + "/api/ask", {"question": "What are semantic tags?"}, ip="9.9.9.5")
    assert data["mode"] == "search-only"


def test_every_project_page_is_in_the_sitemap(base):
    xml = get(base + "/sitemap.xml")[2].decode()
    for p in PROJECTS:
        assert f"https://dhruvii.dev/projects/{p['slug']}<" in xml


def test_demo_pages_render_their_demo_without_js(base):
    expect = {"kv": 'id="kv"', "ba": 'id="roc"', "tata": 'class="tata-fig on"',
              "cities": 'id="cities-chart"', "qa": 'id="ask-form"'}
    for p in PROJECTS:
        html = get(base + f"/projects/{p['slug']}")[2].decode()
        if p["demo_kind"]:
            assert expect[p["demo_kind"]] in html, p["slug"]
            assert "/static/js/demos.js?v=" in html
        else:
            assert 'id="try"' not in html


def test_kv_api(base):
    status, data = post(base + "/api/kv", {"command": "SET a 1", "state": {}}, ip="9.9.8.1")
    assert status == 200 and data["reply"] == "OK" and data["state"]["data"] == {"a": "1"}
    assert post(base + "/api/kv", {"command": "", "state": {}}, ip="9.9.8.1")[0] == 400
    assert post(base + "/api/kv", b"[1,2]", ip="9.9.8.1")[0] == 400


def test_cities_api_uses_snapshot_when_offline(base, monkeypatch):
    from portfolio.demos import cities
    monkeypatch.setattr(cities, "_cache", {"at": 0.0, "result": None})
    monkeypatch.setattr(cities, "fetch_html", lambda: (_ for _ in ()).throw(OSError("offline")))
    monkeypatch.setattr(cities.get_cities, "__defaults__", (False, cities.fetch_html, None))
    status, _, body = get(base + "/api/cities?fresh=1")
    data = json.loads(body)
    assert status == 200 and data["source"] == "snapshot" and data["chart"]["bars"]


def test_rate_limit(base):
    codes = [post(base + "/api/ask", {"question": "zzzz qqqq"}, ip="9.9.9.99")[0] for _ in range(10)]
    assert codes[:8] == [200] * 8 and 429 in codes[8:]


def test_home_previews_use_real_demo_results(base):
    html = get(base + "/")[2].decode()
    for kind in ("qa", "kv", "ba", "tata"):
        assert f'class="pv pv-{kind}"' in html
    assert [r for _, r in m.PREVIEWS["kv"]] == ["OK", "(integer) 42", '"42"']
    assert "Box Model" in m.PREVIEWS["qa"]["title"]


def test_home_leads_to_a_demo(base):
    html = get(base + "/")[2].decode()
    assert 'href="/projects/course-qa#try"' in html
    assert 'id="try"' in get(base + "/projects/course-qa")[2].decode()
    assert " below" not in " ".join(p["tagline"] for p in PROJECTS)

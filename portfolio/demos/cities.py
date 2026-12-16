"""Wikipedia largest-cities pipeline, live.

Same three phases as scraper.py in my Automated-Data-Pipeline-Python repo:
scrape the table, clean the population column, keep the top 10. The original
uses pandas.read_html and matplotlib; those are too heavy for this site's
serverless function, so this version does the same steps with the standard
library and the page draws the chart.

One deliberate change: the original takes "the second table on the page".
Here the table is found by its headers (City, Country), which survives
Wikipedia adding or moving tables.
"""
import json
import re
import time
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

API = ("https://en.wikipedia.org/w/api.php?action=parse&page=List_of_largest_cities"
       "&prop=text&format=json&formatversion=2")
USER_AGENT = "dhruvii.dev portfolio demo (https://dhruvii.dev; python urllib)"
SNAPSHOT = Path(__file__).resolve().parent.parent / "data" / "cities_snapshot.json"
CACHE_SECONDS = 24 * 3600
MIN_REFRESH = 600  # a visitor's "run it again" hits Wikipedia at most every 10 minutes
TIMEOUT = 10

_cache = {"at": 0.0, "result": None}


class TableParser(HTMLParser):
    """Collects every table as a list of rows of cell text."""

    def __init__(self):
        super().__init__()
        self.tables, self._stack = [], []
        self._row = self._cell = None
        self._skip = 0  # inside <sup> (footnote markers) or <style>

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self._stack.append([])
        elif tag == "tr" and self._stack:
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []
        elif tag in ("sup", "style"):
            self._skip += 1

    def handle_endtag(self, tag):
        if tag in ("sup", "style") and self._skip:
            self._skip -= 1
        elif tag in ("td", "th") and self._cell is not None:
            self._row.append(" ".join("".join(self._cell).split()))
            self._cell = None
        elif tag == "tr" and self._row is not None:
            if self._stack:
                self._stack[-1].append(self._row)
            self._row = None
        elif tag == "table" and self._stack:
            self.tables.append(self._stack.pop())

    def handle_data(self, data):
        if self._cell is not None and not self._skip:
            self._cell.append(data)


def find_city_table(tables):
    for rows in tables:
        head = " ".join(" ".join(r) for r in rows[:2]).lower()
        if "city" in head and "country" in head and len(rows) > 20:
            return rows
    raise ValueError("couldn't find the cities table on the page")


def to_int(text):
    digits = re.sub(r"\[.*?\]|[^\d]", "", text)
    return int(digits) if digits else None


def clean(rows, top=10):
    """Phase 2 of scraper.py: keep rows with a numeric population, sort, take the top."""
    cities = []
    for r in rows:
        if len(r) < 3:
            continue
        population = to_int(r[2])
        if population is None:  # header rows, like the original's to_numeric filter
            continue
        cities.append({"city": r[0], "country": r[1], "population": population})
    cities.sort(key=lambda c: c["population"], reverse=True)
    return cities[:top], len(cities)


def fetch_html():
    req = urllib.request.Request(API, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return json.loads(r.read().decode("utf-8"))["parse"]["text"]


def run_pipeline(fetch=fetch_html):
    log = []
    t0 = time.perf_counter()
    html = fetch()
    log.append(f"Phase 1: fetched the Wikipedia page ({len(html) // 1024} KB)")
    parser = TableParser()
    parser.feed(html)
    rows = find_city_table(parser.tables)
    log.append(f"found {len(parser.tables)} tables; the cities table has {len(rows)} rows")
    top, kept = clean(rows)
    log.append(f"Phase 2: cleaned the population column; {kept} cities have a number")
    log.append(f"Phase 3: sorted and kept the top {len(top)}")
    log.append(f"done in {time.perf_counter() - t0:.2f}s")
    return {
        "source": "live",
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "rows": top,
        "log": log,
    }


def latest():
    """What the page shows on first load: the cached live run if there is one,
    otherwise the snapshot. Never touches the network."""
    return dict(_cache["result"]) if _cache["result"] else load_snapshot()


def load_snapshot():
    data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    data["source"] = "snapshot"
    return data


def get_cities(force=False, fetch=fetch_html, now=None):
    """Cached for a day. If Wikipedia can't be reached, fall back to the snapshot."""
    now = time.time() if now is None else now
    age = now - _cache["at"]
    if _cache["result"] and (age < MIN_REFRESH or (not force and age < CACHE_SECONDS)):
        return dict(_cache["result"], cached=True)
    try:
        result = run_pipeline(fetch)
    except Exception as e:  # network, Wikipedia layout change, bad JSON
        result = load_snapshot()
        result["log"] = [f"live run failed ({type(e).__name__}); showing the saved snapshot"]
        return dict(result, cached=False)
    _cache.update(at=now, result=result)
    return dict(result, cached=False)

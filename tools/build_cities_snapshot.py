"""Save portfolio/data/cities_snapshot.json, the fallback for the cities demo.

This runs the original pandas pipeline from my Automated-Data-Pipeline-Python
repo (scraper.py), so the saved numbers come from the real code. It also checks
that the site's stdlib port gives the same top 10.

    python tools/build_cities_snapshot.py
"""
import json
import sys
import urllib.request
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from portfolio.demos import cities  # noqa: E402

URL = "https://en.wikipedia.org/wiki/List_of_largest_cities"


def original_pipeline(html):
    # Phase 1, as in scraper.py: the second table on the page, via a CSV round trip.
    tables = pd.read_html(StringIO(html))
    buf = StringIO()
    tables[1].to_csv(buf, index=False)
    buf.seek(0)
    df_plot = pd.read_csv(buf)

    # Phase 2, as in scraper.py.
    population_column = df_plot.columns[2]
    df_plot = df_plot[pd.to_numeric(df_plot[population_column], errors="coerce").notna()]
    df_plot[population_column] = df_plot[population_column].astype(str).str.replace(",", "", regex=False).astype(int)
    df_top10 = df_plot.sort_values(by=population_column, ascending=False).head(10)
    return [{"city": r[df_plot.columns[0]], "country": r[df_plot.columns[1]], "population": int(r[population_column])}
            for _, r in df_top10.iterrows()]


if __name__ == "__main__":
    req = urllib.request.Request(URL, headers={"User-Agent": cities.USER_AGENT})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
    rows = original_pipeline(html)

    port = cities.run_pipeline()["rows"]
    same = [(a["city"], a["population"]) for a in rows] == [(b["city"], b["population"]) for b in port]
    print("stdlib port matches the pandas pipeline:", same)

    snapshot = {"fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "rows": rows}
    cities.SNAPSHOT.write_text(json.dumps(snapshot, ensure_ascii=False, indent=1), encoding="utf-8")
    print("wrote", cities.SNAPSHOT)
    for r in rows:
        print(f"  {r['city']:<14} {r['country']:<14} {r['population']:>12,}")

import json
import time
from pathlib import Path

import pytest

from portfolio import charts
from portfolio.demos import cities, kv_engine

DATA = Path(__file__).resolve().parent.parent / "portfolio" / "data"


# ---- KV-Engine -------------------------------------------------------------

def run_all(commands):
    state, replies = {}, []
    for c in commands:
        _, pretty, state = kv_engine.run(c, state)
        replies.append(pretty)
    return replies, state


def test_kv_basic_commands_match_redis_style_replies():
    replies, state = run_all([
        "SET city Delhi", "GET city", "GET nope", "INCR n", "INCR n",
        "MSET a 1 b 2", "MGET a b zz", "DBSIZE", "DELETE a", "DELETE a", "KEYS", "FLUSH", "DBSIZE",
    ])
    assert replies == [
        "OK", '"Delhi"', "(nil)", "(integer) 1", "(integer) 2",
        "OK", '1) "1"\n2) "2"\n3) (nil)', "(integer) 4", "(integer) 1", "(integer) 0",
        '1) "city"\n2) "n"\n3) "b"', "OK", "(integer) 0",
    ]
    assert state["data"] == {}


def test_kv_errors_come_from_the_original_handlers():
    replies, _ = run_all(["SET word hello", "INCR word", "BOGUS x", "GET"])
    assert replies[1] == "(error) ERROR: Value is not an integer or out of range"
    assert replies[2] == "(error) ERR unknown command"
    assert replies[3].startswith("(error) ERROR:")  # wrong argument count


def test_kv_expiry_is_checked_on_get():
    _, _, state = kv_engine.run("SET s abc EX 100", {})
    assert state["expiry"]["s"] > time.time()
    state["expiry"]["s"] = time.time() - 1  # pretend time passed
    _, pretty, state = kv_engine.run("GET s", state)
    assert pretty == "(nil)" and "s" not in state["data"]


def test_kv_raw_reply_is_resp():
    raw, _, _ = kv_engine.run("SET a 1", {})
    assert raw == "+OK\r\n"


@pytest.mark.parametrize("command,state", [
    ("", {}),
    ("x" * 201, {}),
    ("GET a", "not a dict"),
    ("GET a", {"data": {"a": 5}}),
    ("GET a", {"data": {}, "expiry": {"a": "soon"}}),
    ("GET a", {"data": {f"k{i}": "v" for i in range(101)}}),
    ("SET big " + "v" * 150, {}),
])
def test_kv_rejects_bad_input(command, state):
    with pytest.raises(kv_engine.BadInput):
        kv_engine.run(command, state)


# ---- Cities pipeline ---------------------------------------------------------

FIXTURE = """
<table><tr><td>nav</td></tr></table>
<table class="wikitable">
<tr><th>City<sup>[a]</sup></th><th>Country</th><th>UN 2025</th></tr>
<tr><th></th><th></th><th>Population</th></tr>
""" + "".join(
    f"<tr><td>City{i}</td><td>Land{i}</td><td>{(30 - i) * 1_000_000:,}<sup>[{i}]</sup></td></tr>"
    for i in range(25)
) + "</table>"


def test_cities_pipeline_parses_and_ranks():
    result = cities.run_pipeline(fetch=lambda: FIXTURE)
    assert result["source"] == "live"
    assert [r["city"] for r in result["rows"][:3]] == ["City0", "City1", "City2"]
    assert result["rows"][0]["population"] == 30_000_000
    assert len(result["rows"]) == 10


def test_cities_falls_back_to_snapshot(monkeypatch):
    monkeypatch.setattr(cities, "_cache", {"at": 0.0, "result": None})

    def offline():
        raise OSError("no network")
    result = cities.get_cities(force=True, fetch=offline)
    assert result["source"] == "snapshot" and len(result["rows"]) == 10


def test_cities_refresh_is_throttled(monkeypatch):
    monkeypatch.setattr(cities, "_cache", {"at": 0.0, "result": None})
    calls = []

    def fetch():
        calls.append(1)
        return FIXTURE
    cities.get_cities(force=True, fetch=fetch, now=1000.0)
    again = cities.get_cities(force=True, fetch=fetch, now=1000.0 + 60)
    assert len(calls) == 1 and again["cached"]
    cities.get_cities(force=True, fetch=fetch, now=1000.0 + cities.MIN_REFRESH + 1)
    assert len(calls) == 2


def test_cities_snapshot_file_is_valid():
    snap = json.loads((DATA / "cities_snapshot.json").read_text(encoding="utf-8"))
    pops = [r["population"] for r in snap["rows"]]
    assert len(pops) == 10 and pops == sorted(pops, reverse=True)


# ---- BA lab and Tata data ------------------------------------------------------

def test_ba_lab_matches_the_notebook_and_behaves():
    model = json.loads((DATA / "ba_lab.json").read_text())["model"]
    rows = model["thresholds"]
    assert len(rows) == 101
    at_half = next(r for r in rows if r["t"] == 0.5)
    # The notebook's printed confusion matrix.
    assert (at_half["tn"], at_half["fp"], at_half["fn"], at_half["tp"]) == (8323, 197, 1267, 213)
    recalls = [charts.classify(r)["recall"] for r in rows]
    assert all(a >= b for a, b in zip(recalls, recalls[1:]))  # raising the bar never finds more
    for r in rows:
        assert r["tp"] + r["fp"] + r["fn"] + r["tn"] == model["test_size"]
        m = charts.classify(r)
        assert 0 <= m["precision"] <= 1 and 0 <= m["recall"] <= 1
    assert 0.5 < model["auc"] < 1


def test_tata_data_is_consistent():
    d = json.loads((DATA / "tata.json").read_text(encoding="utf-8"))
    assert d["rows"] == 500 and d["delinquent"] == round(d["base_rate"] * d["rows"])
    for groups in d["features"].values():
        assert sum(g["n"] for g in groups) <= d["rows"]
        assert all(0 <= g["rate"] <= 1 for g in groups)


def test_bar_geometry_scales_to_the_largest_value():
    ch = charts.hbars([("a", 2, ""), ("b", 1, "")], fmt=str)
    widths = [b["value_x"] - ch["x0"] - 8 for b in ch["bars"]]
    assert widths[0] == pytest.approx(ch["plot_w"]) and widths[1] == pytest.approx(ch["plot_w"] / 2)

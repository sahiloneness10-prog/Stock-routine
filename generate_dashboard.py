"""
Static watchlist dashboard generator
=====================================
Fetches 3-day / 1-week / 1-month price moves, a volume shift and recent
headlines for every ticker in the watchlist, then bakes the data into a
self-contained ``dashboard.html`` (from ``dashboard_template.html``).

The output is a single file you can open in any browser, email, or publish —
ideal for a scheduled snapshot. For the interactive version run ``app.py``.

Usage:
    python generate_dashboard.py            # writes dashboard.html
    python generate_dashboard.py out.html   # custom output path
"""
from __future__ import annotations

import datetime as dt
import html
import json
import re
import sys

import numpy as np
import yfinance as yf

TICKERS = [
    "VENU", "DUKR", "LNZA", "SIDU", "STLTECH.NS", "HFCL.NS", "TEJASNET.NS",
    "HLIT", "NBIS", "PENG", "NOK", "SLOIF", "TE", "FLNC", "MITK", "HUMA",
    "AAOI", "BE", "SWMR", "AMPX", "KRKNF", "AXTI", "COHR", "VYX", "NATL",
    "FLTR.L", "LODE", "SATL", "SNDK", "MOH", "HAL", "PFE", "EWZ", "MELI",
    "DUOL", "KLAR", "FIG", "ASML", "TATE.L", "HAIN", "XIACY", "VWSYF", "ZETA",
    "GYM.L", "GNC.L", "BYDDY", "BYND", "DKS", "OTLY", "SNOW", "SAP", "WDAY",
    "MKS.L", "JD.L", "TRN.L", "NTPCGREEN.NS", "HMC", "GSK.L", "TSM",
    "TIMEX.BO", "0HAO.IL", "NVDA", "BT-A.L", "JDW.L", "SBRY.L", "ADTN",
]

# Trading-day look-backs for each window.
WINDOWS = {"d3": 3, "w1": 5, "m1": 21}

# How many of the biggest movers to pull news for.
NEWS_COUNT = 22


def _pct(series, periods):
    s = series.dropna()
    if len(s) <= periods:
        return None
    prev = s.iloc[-1 - periods]
    if prev == 0 or np.isnan(prev):
        return None
    val = (s.iloc[-1] - prev) / prev * 100
    return None if np.isnan(val) else round(float(val), 2)


def _vol_change(volume):
    v = volume.dropna()
    if len(v) < 6:
        return None
    latest = v.iloc[-1]
    baseline = v.iloc[-21:-1].mean() if len(v) > 21 else v.iloc[:-1].mean()
    if not baseline or np.isnan(baseline):
        return None
    r = (latest - baseline) / baseline * 100
    return None if np.isnan(r) else round(float(r), 1)


def _clean(text):
    text = re.sub(r"<[^>]+>", "", text or "")
    return html.unescape(text).strip()


def fetch():
    import pandas as pd

    print("Downloading prices for %d tickers…" % len(TICKERS), file=sys.stderr)
    data = yf.download(
        TICKERS, period="3mo", interval="1d", group_by="ticker",
        auto_adjust=True, progress=False, threads=True,
    )

    def series(ticker, field):
        try:
            s = data[ticker][field] if hasattr(data.columns, "levels") else data[field]
        except (KeyError, TypeError):
            return pd.Series(dtype="float64")
        return pd.to_numeric(s, errors="coerce").dropna()

    rows = []
    for t in TICKERS:
        close = series(t, "Close")
        volume = series(t, "Volume")
        if close.empty:
            rows.append({"t": t, "ok": False})
            continue
        rows.append({
            "t": t, "ok": True,
            "price": round(float(close.iloc[-1]), 2),
            "d3": _pct(close, WINDOWS["d3"]),
            "w1": _pct(close, WINDOWS["w1"]),
            "m1": _pct(close, WINDOWS["m1"]),
            "vol": _vol_change(volume),
            "spark": [round(float(x), 4) for x in close.iloc[-22:].tolist()],
        })

    ok = [r for r in rows if r["ok"]]
    movers = sorted(
        [r for r in ok if r.get("w1") is not None],
        key=lambda r: abs(r.get("w1") or 0) + abs(r.get("d3") or 0) / 2,
        reverse=True,
    )[:NEWS_COUNT]
    targets = [r["t"] for r in movers]

    news = {}
    print("Fetching news for %d movers…" % len(targets), file=sys.stderr)
    for t in targets:
        try:
            raw = yf.Ticker(t).news or []
        except Exception:
            raw = []
        items = []
        for e in raw[:4]:
            c = e.get("content", e) if isinstance(e, dict) else {}
            if not c:
                continue
            prov = c.get("provider") or {}
            link = c.get("clickThroughUrl") or c.get("canonicalUrl") or {}
            items.append({
                "title": _clean(c.get("title", "")),
                "summary": _clean(c.get("summary") or c.get("description") or "")[:260],
                "pub": prov.get("displayName", "") if isinstance(prov, dict) else "",
                "url": link.get("url", "") if isinstance(link, dict) else "",
                "date": c.get("pubDate") or c.get("displayTime") or "",
            })
        items = [i for i in items if i["title"]]
        if items:
            news[t] = items

    return {
        "generated": dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        "rows": rows,
        "news": news,
        "news_targets": targets,
    }


def build(payload, template_path="dashboard_template.html", out_path="dashboard.html"):
    tpl = open(template_path, encoding="utf-8").read()
    blob = json.dumps(payload).replace("</", "<\\/")  # keep </script> intact
    out = tpl.replace("__DATA__", blob)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(out)
    ok = sum(1 for r in payload["rows"] if r["ok"])
    print("Wrote %s — %d/%d tickers, news for %d."
          % (out_path, ok, len(payload["rows"]), len(payload["news"])), file=sys.stderr)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "dashboard.html"
    build(fetch(), out_path=out)

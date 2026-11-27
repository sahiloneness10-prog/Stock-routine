"""
Generate the static Watchlist Pulse dashboard (index.html).

Fetches 3-month OHLCV for every ticker, computes 3-day / 1-week / 1-month price
moves and a volume shift, pulls recent news for the most active names, then
injects everything into dashboard_template.html.

Run:  python3 generate.py      (needs: yfinance, pandas, numpy)

This is the batch counterpart to app.py (the interactive Streamlit view); it
bakes a point-in-time snapshot into a single self-contained HTML file suitable
for publishing or emailing.
"""
from __future__ import annotations
import json, re, html, datetime as dt, sys, pathlib
import pandas as pd
import yfinance as yf

HERE = pathlib.Path(__file__).resolve().parent

TICKERS = [
    "VENU","DUKR","LNZA","SIDU","STLTECH.NS","HFCL.NS","TEJASNET.NS",
    "HLIT","NBIS","PENG","NOK","SLOIF","TE","FLNC","MITK","HUMA",
    "AAOI","BE","SWMR","AMPX","KRKNF","AXTI","COHR","VYX","NATL",
    "FLTR.L","LODE","SATL","SNDK","MOH","HAL","PFE","EWZ","MELI",
    "DUOL","KLAR","FIG","ASML","TATE.L","HAIN","XIACY","VWSYF","ZETA",
    "GYM.L","GNC.L","BYDDY","BYND","DKS","OTLY","SNOW","SAP","WDAY",
    "MKS.L","JD.L","TRN.L","NTPCGREEN.NS","HMC","GSK.L","TSM",
    "TIMEX.BO","0HAO.IL","NVDA","BT-A.L","JDW.L","SBRY.L","ADTN",
]

# Hand-curated highlight cards: the news context behind the biggest moves.
# Edit each run to reflect the current drivers; cards whose ticker/window has no
# data are dropped automatically.
HIGHLIGHTS = [
    {"ticker": "OTLY", "kind": "up",   "win": "d3", "tag": "3-day surge · deal",
     "hl": "Verlinvest lifts its Oatly stake via a China Resources buy-out — shares more than doubled.",
     "src": "Just Drinks / Just Food"},
    {"ticker": "FLNC", "kind": "up",   "win": "d3", "tag": "3-day jump · guidance",
     "hl": "Fluence Energy jumped on its latest update and a growing order book, despite an analyst execution-risk cut.",
     "src": "Simply Wall St."},
    {"ticker": "NVDA", "kind": "up",   "win": "d3", "tag": "3-day rebound · macro",
     "hl": "Nvidia bounced as investors piled back into battered AI names and Nasdaq futures surged.",
     "src": "Reuters / Yahoo Finance"},
    {"ticker": "DKS",  "kind": "up",   "win": "d3", "tag": "3-day · retail",
     "hl": "Dick's Sporting Goods rallied into Black Friday; tariff worries weigh more on peers than on it.",
     "src": "Bloomberg / TIKR"},
    {"ticker": "TE",   "kind": "down", "win": "w1", "tag": "1-week slide · earnings",
     "hl": "T1 Energy fell on cash-flow pressure after Q3 results, down sharply over the month.",
     "src": "Simply Wall St. / Zacks"},
    {"ticker": "NBIS", "kind": "down", "win": "w1", "tag": "1-week drop · AI selloff",
     "hl": "Nebius slid with the AI complex, off heavily on the month even as some call it oversold.",
     "src": "Simply Wall St. / 24/7 Wall St."},
    {"ticker": "SNDK", "kind": "down", "win": "w1", "tag": "1-week drop · post-split",
     "hl": "Sandisk kept falling after its 8-for-1 split, now trading under 3x earnings following a sharp crash.",
     "src": "Barchart / Motley Fool"},
    {"ticker": "AAOI", "kind": "down", "win": "m1", "tag": "1-month slump · optical",
     "hl": "Applied Optoelectronics slid on the month as the optical-networking trade unwound.",
     "src": "Insider Monkey / Zacks"},
    {"ticker": "VWSYF","kind": "vol",  "win": "vol","tag": "volume spike",
     "hl": "Vestas Wind Systems saw volume multiples above its 20-day average — unusual activity worth a look.",
     "src": "Volume vs 20-day avg"},
]

WINDOWS = {"d3": 3, "w1": 5, "m1": 21}


def _series(data, t, field):
    try:
        s = data[t][field] if isinstance(data.columns, pd.MultiIndex) else data[field]
    except (KeyError, TypeError):
        return pd.Series(dtype="float64")
    return pd.to_numeric(s, errors="coerce").dropna()


def _pct(s, periods):
    s = s.dropna()
    if len(s) <= periods:
        return None
    prev = s.iloc[-1 - periods]
    if prev == 0 or pd.isna(prev):
        return None
    return float((s.iloc[-1] - prev) / prev * 100)


def _vol_change(v):
    v = v.dropna()
    if len(v) < 6:
        return None
    latest = v.iloc[-1]
    base = v.iloc[-21:-1].mean() if len(v) > 21 else v.iloc[:-1].mean()
    if not base or pd.isna(base):
        return None
    return float((latest - base) / base * 100)


def _clean(text):
    return html.unescape(re.sub(r"<[^>]+>", "", text or "")).strip()


def _news(t, limit=4):
    try:
        raw = yf.Ticker(t).news or []
    except Exception:
        return []
    out = []
    for e in raw[:limit]:
        c = e.get("content", e) if isinstance(e, dict) else {}
        if not c:
            continue
        prov = c.get("provider") or {}
        link = c.get("clickThroughUrl") or c.get("canonicalUrl") or {}
        out.append({
            "title": _clean(c.get("title", "")),
            "summary": _clean(c.get("summary") or c.get("description") or "")[:260],
            "publisher": prov.get("displayName", "") if isinstance(prov, dict) else "",
            "url": link.get("url", "") if isinstance(link, dict) else "",
            "published": c.get("pubDate") or c.get("displayTime") or "",
            "type": c.get("contentType", ""),
        })
    return out


def collect():
    print("Downloading prices…", file=sys.stderr)
    data = yf.download(TICKERS, period="3mo", interval="1d", group_by="ticker",
                       auto_adjust=True, progress=False, threads=True)
    rows = []
    for t in TICKERS:
        close, vol = _series(data, t, "Close"), _series(data, t, "Volume")
        if close.empty:
            rows.append({"ticker": t, "ok": False})
            continue
        rows.append({
            "ticker": t, "ok": True, "price": float(close.iloc[-1]),
            "d3": _pct(close, 3), "w1": _pct(close, 5), "m1": _pct(close, 21),
            "vol": _vol_change(vol),
            "spark": [round(float(x), 4) for x in close.iloc[-30:].tolist()],
            "news": [],
        })
    print("Fetching news for the most active names…", file=sys.stderr)
    ok = [r for r in rows if r.get("ok")]
    ok.sort(key=lambda r: max(abs(r.get(k) or 0) for k in ("d3", "w1", "m1")), reverse=True)
    targets = {r["ticker"] for r in ok[:40]}
    for r in rows:
        if r.get("ok") and r["ticker"] in targets:
            r["news"] = _news(r["ticker"])
    return {
        "generated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "rows": rows, "count": len(TICKERS),
        "loaded": sum(1 for r in rows if r.get("ok")),
    }


def build(data):
    byt = {r["ticker"]: r for r in data["rows"] if r.get("ok")}
    highlights = []
    for h in HIGHLIGHTS:
        lead = byt.get(h["ticker"], {}).get(h["win"])
        if lead is None:
            continue
        highlights.append({"ticker": h["ticker"], "kind": h["kind"], "lead": lead,
                           "tag": h["tag"], "hl": h["hl"], "src": h["src"]})
    data["highlights"] = highlights
    tmpl = (HERE / "dashboard_template.html").read_text()
    out = tmpl.replace("__DATA_JSON__", json.dumps(data, separators=(",", ":")))
    (HERE / "index.html").write_text(out)
    return highlights


if __name__ == "__main__":
    payload = collect()
    hl = build(payload)
    (HERE / "data.json").write_text(json.dumps(payload, separators=(",", ":")))
    print(f"Wrote index.html — {payload['loaded']}/{payload['count']} tickers, "
          f"{len(hl)} highlight cards.", file=sys.stderr)

"""
Build a self-contained static watchlist dashboard.

Fetches 3-day / 1-week / 1-month price moves, a 20-day volume shift and recent
news (with a regulatory / material-event flag) for every ticker, then writes a
standalone page you can open in any browser or host on GitHub Pages:

    dist/index.html   -- the dashboard (uses dashboard_template.html, unchanged)
    dist/data.json    -- the data it loads

Unlike ``app.py`` (Streamlit, needs a running server), this output is a plain
page: open dist/index.html directly, or push dist/ to any static host.

    python build_dashboard.py
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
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

# Trading-day look-backs per window.
WINDOWS = {"d3": 3, "w1": 5, "m1": 21}

# Keywords that mark a headline as potentially price-moving / regulatory.
MATERIAL = re.compile(
    r"\b(FDA|SEC|regulat|approv|lawsuit|antitrust|investigat|probe|tariff|"
    r"sanction|ruling|court|settlement|fine|recall|compliance|licen|patent|"
    r"merger|acqui|guidance|earnings|downgrade|upgrade|dividend|buyback|"
    r"offering|bankrupt|delist)",
    re.I,
)

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "dashboard_template.html"
OUT_DIR = HERE / "dist"


def _series(data: pd.DataFrame, ticker: str, field: str) -> pd.Series:
    try:
        s = data[ticker][field] if isinstance(data.columns, pd.MultiIndex) else data[field]
    except (KeyError, TypeError):
        return pd.Series(dtype="float64")
    return pd.to_numeric(s, errors="coerce").dropna()


def _pct(series: pd.Series, periods: int):
    s = series.dropna()
    if len(s) <= periods:
        return None
    prev = s.iloc[-1 - periods]
    if prev == 0:
        return None
    return round((s.iloc[-1] - prev) / prev * 100, 2)


def _volume_change(volume: pd.Series):
    v = volume.dropna()
    if len(v) < 6:
        return None
    latest = v.iloc[-1]
    baseline = v.iloc[-21:-1].mean() if len(v) > 21 else v.iloc[:-1].mean()
    if not baseline or np.isnan(baseline):
        return None
    return round((latest - baseline) / baseline * 100, 1)


def _clean(text: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", text or "")).strip()


def _fmt_date(value: str) -> str:
    if not value:
        return ""
    try:
        return dt.datetime.fromisoformat(str(value).replace("Z", "+00:00")).strftime("%b %d")
    except (ValueError, AttributeError):
        return str(value)[:10]


def _meta_and_news(ticker: str):
    currency, news = "", []
    try:
        tk = yf.Ticker(ticker)
        try:
            currency = getattr(tk.fast_info, "currency", "") or ""
        except Exception:
            pass
        try:
            raw = tk.news or []
        except Exception:
            raw = []
        for entry in raw[:6]:
            c = entry.get("content", entry) if isinstance(entry, dict) else {}
            if not c:
                continue
            provider = c.get("provider") or {}
            link = c.get("clickThroughUrl") or c.get("canonicalUrl") or {}
            title = c.get("title", "Untitled")
            summary = _clean(c.get("summary") or c.get("description") or "")[:200]
            news.append({
                "title": title,
                "summary": summary,
                "publisher": provider.get("displayName", "") if isinstance(provider, dict) else "",
                "url": link.get("url", "") if isinstance(link, dict) else "",
                "date": _fmt_date(c.get("pubDate") or c.get("displayTime") or ""),
                "flag": bool(MATERIAL.search(title + " " + summary)),
            })
    except Exception:
        pass
    return ticker, currency, news


def build() -> dict:
    print(f"Downloading prices for {len(TICKERS)} tickers…")
    data = yf.download(
        TICKERS, period="3mo", interval="1d", group_by="ticker",
        auto_adjust=True, progress=False, threads=True,
    )

    print("Fetching news & metadata…")
    meta = {}
    with ThreadPoolExecutor(max_workers=12) as pool:
        for ticker, currency, news in pool.map(_meta_and_news, TICKERS):
            meta[ticker] = {"cur": currency, "news": news}

    rows = []
    for ticker in TICKERS:
        close = _series(data, ticker, "Close")
        info = meta[ticker]
        if close.empty:
            rows.append({"t": ticker, "price": None, "cur": info["cur"],
                         "d3": None, "w1": None, "m1": None, "vol": None,
                         "news": info["news"], "ok": False})
            continue
        row = {
            "t": ticker, "price": round(float(close.iloc[-1]), 2), "cur": info["cur"],
            "vol": _volume_change(_series(data, ticker, "Volume")),
            "news": info["news"], "ok": True,
        }
        for key, periods in WINDOWS.items():
            row[key] = _pct(close, periods)
        rows.append(row)

    return {
        "generated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "rows": rows,
    }


def main() -> None:
    payload = build()
    OUT_DIR.mkdir(exist_ok=True)
    shutil.copyfile(TEMPLATE, OUT_DIR / "index.html")
    with open(OUT_DIR / "data.json", "w") as f:
        json.dump(payload, f, separators=(",", ":"))

    ok = sum(1 for r in payload["rows"] if r["ok"])
    failed = [r["t"] for r in payload["rows"] if not r["ok"]]
    news_total = sum(len(r["news"]) for r in payload["rows"])
    print(f"\nWrote {OUT_DIR}/index.html and data.json")
    print(f"  {ok}/{len(TICKERS)} tickers resolved · {news_total} headlines")
    if failed:
        print(f"  no data for: {', '.join(failed)}")


if __name__ == "__main__":
    main()

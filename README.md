# Stock Movement Review

A scheduled routine that produces a visual **Watchlist Stock Movement Review** dashboard:
3-day / 1-week / 1-month price % changes, volume change vs the 20-session average, and
curated news / regulatory / sector headlines that help explain recent moves.

## Live dashboard

The routine publishes a Claude **Data (Dashboard)** artifact — a self-contained page you can
open on your phone or laptop (no server to run). Latest link and id are in
[`ARTIFACT_SLUG.txt`](ARTIFACT_SLUG.txt):

> https://claude.ai/artifact/9DRcmkZtEuSPLedmiUCWzk

Each run regenerates the price/volume snapshot and refreshes the news, then updates the dashboard.

## How it's built

```
scripts/fetch.sh        # pull 3mo daily OHLCV for every ticker from Yahoo Finance -> scripts/raw/
scripts/parse.py        # compute 3D/1W/1M % change + volume Δ -> scripts/metrics.json
scripts/build_data.py   # shape movers.json + curated news.json (news is researched per run)
dashboard/index.html    # the dashboard page (uses the Data artifact runtime: d3 + dash)
data/movers.json        # latest price/volume snapshot (dashboard dataset)
data/news.json          # latest curated headlines (dashboard dataset)
```

Run locally:

```bash
bash scripts/fetch.sh
python3 scripts/parse.py
python3 scripts/build_data.py
cp scripts/movers.json data/movers.json && cp scripts/news.json data/news.json
```

The data files are uploaded to the dashboard as assets and the page draws them; every figure
is traceable to its source in the dashboard's **Sources** panel.

## Watchlist

66 tickers across US/ADR, UK (`.L`), India (`.NS`/`.BO`) and Tel Aviv (`.IL`) listings — see
[`scripts/tickers.txt`](scripts/tickers.txt). Prices are shown in each listing's native currency,
so the **% columns** (not price levels) are what's comparable across rows.

## Notes

- `0HAO.IL` (not found / delisted) and `FLTR.L` (insufficient history) currently return no usable data.
- There is also an older `app.py` Streamlit version for running an interactive dashboard locally
  (`streamlit run app.py`); the published artifact is the primary, phone-friendly deliverable.
- Informational only — not investment advice; Yahoo Finance data may be delayed.

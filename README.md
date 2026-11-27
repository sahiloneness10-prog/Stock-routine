# Stock-routine

A watchlist dashboard showing momentum (3-day / 1-week / 1-month price moves),
volume shifts and the latest news / regulatory headlines for a custom list of
tickers.

Two ways to view it:

| File | What it is | Run |
| --- | --- | --- |
| `generate.py` | Batch generator — bakes a point-in-time snapshot into a single self-contained `index.html` (great for publishing, emailing, or a scheduled routine). | `python3 generate.py` → open `index.html` |
| `app.py` | Interactive Streamlit app — live refresh, sortable table, heatmap, per-ticker candlestick charts and news. | `streamlit run app.py` |
| `main.py` | Plain command-line summary. | `python3 main.py` |

## Install

```bash
pip install -r requirements.txt
```

## The static dashboard (`generate.py`)

`generate.py` downloads ~3 months of OHLCV for every ticker via Yahoo Finance,
computes the percentage moves and a volume change (latest session vs its
trailing 20-day average), pulls recent headlines for the most active names, and
injects it all into `dashboard_template.html` to produce `index.html` — a
self-contained, theme-aware page with a KPI strip, curated "what moved and why"
cards, a sortable momentum table with sparklines, and a news rail.

Edit the `TICKERS` list (and the `HIGHLIGHTS` cards) at the top of `generate.py`
to change the watchlist.

> Informational only — not investment advice. Yahoo Finance data may be delayed
> and some tickers may fail to resolve.

# Stock-routine

A watchlist dashboard that tracks short-term price momentum, volume shifts and
market-moving news across a custom list of tickers (US, UK, India and other
markets).

Each name is scored on:

- **3-day / 1-week / 1-month** % price change
- **Volume Δ** — latest session vs the trailing 20-day average
- **News, releases & regulatory updates** — recent headlines, with a heuristic
  flag for regulatory / legal / earnings / M&A / capital-structure events

## Two ways to view it

### 1. Static dashboard (no server) — `build_dashboard.py`

Builds a self-contained page you can open in any browser or host on GitHub Pages.

```bash
pip install -r requirements.txt
python build_dashboard.py          # writes dist/index.html + dist/data.json
open dist/index.html               # or push dist/ to any static host
```

The page is a single sortable, filterable view: KPI tiles, top gainers/decliners
bar charts, a heatmap table (click a row to focus its news) and a searchable news
feed. `dist/` is a generated snapshot and is git-ignored — rerun the script to
refresh. The layout lives in `dashboard_template.html`.

### 2. Interactive app — `app.py` (Streamlit)

```bash
pip install -r requirements.txt
streamlit run app.py
```

Adds candlestick charts and a per-ticker news drill-down, with live refresh.

### Quick terminal summary — `main.py`

```bash
python main.py
```

## Editing the watchlist

The ticker list is defined at the top of `build_dashboard.py`, `app.py` and
`main.py`. Use Yahoo Finance symbols (e.g. `NVDA`, `GSK.L`, `HFCL.NS`,
`TIMEX.BO`). A couple of symbols may fail to resolve if they are delisted or have
relisted on another exchange.

---

*Informational only — not investment advice. Data via Yahoo Finance and may be
delayed.*

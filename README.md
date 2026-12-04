# Stock-routine

Momentum & news tracker for a custom stock watchlist. For every ticker it
reports **3-day, 1-week and 1-month % price change**, a **volume shift** (latest
session vs the trailing 20-session average) and recent **headlines, releases and
regulatory items** for the biggest movers.

## Three ways to run it

| File | What it does |
|------|--------------|
| `generate_dashboard.py` | Builds a self-contained **`dashboard.html`** with the data baked in — a single file you can open, email or publish. Ideal for a scheduled snapshot. |
| `app.py` | Interactive **Streamlit** dashboard (sortable table, heatmap, candlestick charts, per-ticker news). Run with `streamlit run app.py`. |
| `main.py` | Plain-text command-line summary. |

## Setup

```bash
pip install -r requirements.txt
```

## Generate the static dashboard

```bash
python generate_dashboard.py            # writes dashboard.html
python generate_dashboard.py out.html   # custom path
```

Open the resulting HTML in any browser. It is theme-aware (light/dark), works on
mobile, and lets you sort, filter and search the watchlist.

## Editing the watchlist

Edit the `TICKERS` list in `generate_dashboard.py` (and `app.py` / `main.py` if
you use those). Use the Yahoo Finance symbol, including the exchange suffix for
non-US listings (`.NS` India, `.L` London, `.BO` Bombay, `.IL` Tel Aviv, etc.).

---

Data via Yahoo Finance and may be delayed. Informational only — not investment advice.

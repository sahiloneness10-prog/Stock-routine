import json, os, glob, math

RAW = os.path.join(os.path.dirname(__file__), "raw")

def pct(series, periods):
    s = [x for x in series if x is not None]
    if len(s) <= periods:
        return None
    prev = s[-1 - periods]
    if not prev:
        return None
    return (s[-1] - prev) / prev * 100.0

def vol_change(vol):
    v = [x for x in vol if x is not None]
    if len(v) < 6:
        return None
    latest = v[-1]
    base = v[-21:-1] if len(v) > 21 else v[:-1]
    base = [x for x in base if x is not None]
    if not base:
        return None
    avg = sum(base) / len(base)
    if not avg:
        return None
    return (latest - avg) / avg * 100.0

rows = []
failed = []
for path in sorted(glob.glob(os.path.join(RAW, "*.json"))):
    t = os.path.basename(path)[:-5]
    try:
        data = json.load(open(path))
    except Exception:
        failed.append(t); continue
    res = (data.get("chart") or {}).get("result")
    if not res:
        failed.append(t); continue
    r = res[0]
    meta = r.get("meta", {})
    ts = r.get("timestamp") or []
    quote = (r.get("indicators", {}).get("quote") or [{}])[0]
    closes = quote.get("close") or []
    vols = quote.get("volume") or []
    # pair & clean by valid close
    closes_clean = [c for c in closes if c is not None]
    if not closes_clean:
        failed.append(t); continue
    price = meta.get("regularMarketPrice") or closes_clean[-1]
    row = {
        "ticker": t,
        "price": price,
        "currency": meta.get("currency", ""),
        "exch": meta.get("fullExchangeName", ""),
        "name": meta.get("shortName") or meta.get("longName") or t,
        "d3": pct(closes, 3),
        "w1": pct(closes, 5),
        "m1": pct(closes, 21),
        "dayChg": meta.get("regularMarketChangePercent"),
        "volChg": vol_change(vols),
        "fiftyTwoHigh": meta.get("fiftyTwoWeekHigh"),
        "fiftyTwoLow": meta.get("fiftyTwoWeekLow"),
        "npoints": len(closes_clean),
    }
    rows.append(row)

out = {"rows": rows, "failed": failed}
json.dump(out, open(os.path.join(os.path.dirname(__file__), "metrics.json"), "w"), indent=1)
print(f"parsed={len(rows)} failed={failed}")
# quick movers summary
def g(r,k):
    v=r.get(k); return v if v is not None else -999
print("\nTop 1W gainers:")
for r in sorted(rows, key=lambda r: g(r,'w1'), reverse=True)[:6]:
    print(f"  {r['ticker']:12} {r['w1']:+.1f}%  (3d {r['d3']}, 1m {r['m1']})")
print("Top 1W losers:")
for r in sorted(rows, key=lambda r: (r['w1'] if r['w1'] is not None else 999))[:6]:
    print(f"  {r['ticker']:12} {r['w1']:+.1f}%")
print("Biggest volume spikes:")
for r in sorted(rows, key=lambda r: g(r,'volChg'), reverse=True)[:6]:
    print(f"  {r['ticker']:12} vol {r['volChg']:+.0f}%  (1w {r['w1']})")

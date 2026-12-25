import json, os
HERE = os.path.dirname(__file__)
d = json.load(open(os.path.join(HERE, "metrics.json")))

def region(t):
    if t.endswith(".NS") or t.endswith(".BO"): return "India"
    if t.endswith(".L"): return "UK"
    if t.endswith(".IL"): return "Israel"
    return "US / ADR"

def rnd(v, n):
    return round(v, n) if isinstance(v, (int, float)) else None

movers = []
for r in d["rows"]:
    movers.append({
        "ticker": r["ticker"],
        "name": r["name"],
        "region": region(r["ticker"]),
        "currency": r.get("currency") or "",
        "exchange": r.get("exch") or "",
        "price": rnd(r.get("price"), 2),
        "chg3d": rnd(r.get("d3"), 1),
        "chg1w": rnd(r.get("w1"), 1),
        "chg1m": rnd(r.get("m1"), 1),
        "volChg": rnd(r.get("volChg"), 0),
    })
# sort by 1w desc for a stable default
movers.sort(key=lambda x: (x["chg1w"] is None, -(x["chg1w"] or 0)))

# ---- Curated market-moving news (researched) ----
news = [
 {"ticker":"MARKET","company":"Market backdrop","date":"2026-12-10","category":"Macro","impact":"Negative",
  "headline":"Nasdaq 100 drops ~3% as AI-funding fears and a hawkish Fed jolt tech",
  "detail":"The Fed raised its key rate a quarter point and projected two more hikes in 2027; the semiconductor index fell 4.7%. Pressures AI, semis and optical names across the watchlist.",
  "url":"https://247wallst.com/investing/2026/12/11/the-nasdaqs-2026-gain-is-almost-gone-after-a-3-plunge/"},
 {"ticker":"MARKET","company":"Market backdrop","date":"2026-12-22","category":"Regulatory","impact":"Negative",
  "headline":"House passes China chip-export package 331-0; awaits President's signature",
  "detail":"New export curbs weighed on optical and semiconductor names including AAOI, COHR and SNDK.",
  "url":"https://247wallst.com/investing/2026/12/22/cfo-stefan-murry-sold-about-147000-of-applied-optoelectronics-stock-this-month-today-its-sinking-10-as-china-chip-curbs-hit-optical-stocks/"},
 {"ticker":"HUMA","company":"Humacyte","date":"2026-12-09","category":"News","impact":"Positive",
  "headline":"Humacyte publishes BioVascular Pancreas preclinical data",
  "detail":"Peer-reviewed study showed >80% beta-cell survival at 2 months in non-human primates. Follows Q3 results where Symvess commercial revenue more than doubled. Shares jumped ~33% on the week on ~3x average volume.",
  "url":"https://finviz.com/news/431809/humacyte-publishes-preclinical-biovascular-pancreas-data-showing-sustained-beta-cell-survival"},
 {"ticker":"HUMA","company":"Humacyte","date":"2026-12-03","category":"Regulatory","impact":"Mixed",
  "headline":"Notice of proposed settlement of stockholder derivative actions",
  "detail":"A North Carolina federal court granted preliminary approval on Nov 23, 2026; notice aimed at holders of record as of Nov 13, 2026.",
  "url":"https://finviz.com/news/430022/humacyte-announces-notice-of-proposed-settlement-of-stockholder-derivative-actions"},
 {"ticker":"TE","company":"T1 Energy","date":"2026-12-04","category":"Regulatory","impact":"Negative",
  "headline":"Law firm opens investigation into T1's 45X tax-credit claims; SEC scrutiny cited",
  "detail":"Hagens Berman said it is investigating the company's accounting and disclosures. Alongside a short-seller report (Culper Research called it a 'failed EV battery SPAC') and a ~$280M convertible debt/equity raise, shares fell ~32% on the week on ~2.7x volume to around $1.",
  "url":"https://newsable.asianetnews.com/markets/t1-energy-dives-12-as-culper-research-takes-a-short-position-saying-company-is-a-failed-ev-battery-spac-articleshow-gtcbilo"},
 {"ticker":"BYND","company":"Beyond Meat","date":"2026-12-17","category":"Leadership","impact":"Negative",
  "headline":"Beyond Meat names interim CEO; founder Ethan Brown steps down",
  "detail":"COO Brijesh Krishnaswamy appointed interim president and CEO; the board began a search for a permanent successor. Q3 revenue fell 8.1%, debt stood at ~$314M, and the company has warned it could fail Nasdaq listing rules. Shares fell ~20% on the week.",
  "url":"https://finviz.com/news/435224/beyond-meat-announces-leadership-transition-appoints-brijesh-krishnaswamy-interim-president-and-chief-executive-officer"},
 {"ticker":"ADTN","company":"ADTRAN Holdings","date":"2026-12-09","category":"News","impact":"Positive",
  "headline":"ADTRAN rebounds sharply off its November low",
  "detail":"Up ~25% in a week and ~68% over the month with no single disclosed catalyst; recent news flow concerned customer rollouts (5G in the Channel Islands and Isle of Man) plus positive Needham commentary.",
  "url":"https://kalkine.com.au/news/technology/adtran-holdings-nasdaqadtn-adds-2536-in-a-week-which-events-explain-the-gain"},
 {"ticker":"LNZA","company":"LanzaTech Global","date":"2026-12-14","category":"News","impact":"Mixed",
  "headline":"Second LanzaTech-technology plant earns ISCC EU RCF certification",
  "detail":"The Ningxia Binze ethanol plant certification opens EU road/marine fuel and EU/UK aviation markets. Shares rose ~13% on the week but remain down ~42% on the month and ~84% over a year; releases flag Nasdaq listing risk.",
  "url":"https://finviz.com/news/433045/second-bio-fermentation-facility-using-lanzatech-technology-achieves-iscc-eu-rcf-certification"},
 {"ticker":"SATL","company":"Satellogic","date":"2026-12-10","category":"News","impact":"Positive",
  "headline":"Satellogic signs $13M deal to deliver in-orbit NewSat to a government customer",
  "detail":"Reported as its fifth such agreement in 12 months. New CFO Kevin McDonnell starts Dec 28. Shares up ~18% on the week and ~33% year-to-date (note the 3-day move is negative after an early-week pop).",
  "url":"https://finviz.com/news/432226/satellogic-signs-13-million-agreement-to-deliver-in-orbit-newsat-satellite-to-an-international-government-customer"},
 {"ticker":"AAOI","company":"Applied Optoelectronics","date":"2026-12-22","category":"Sector","impact":"Negative",
  "headline":"Optical stocks slide on China chip curbs; AAOI ~-10% on the day",
  "detail":"AI-infrastructure funding fears plus the House chip-export package hit the optical-networking trade; the CFO disclosed share sales described as routine. Down ~14% on the week.",
  "url":"https://finance.yahoo.com/markets/stocks/articles/applied-optoelectronics-slumps-10-lumentum-164130403.html"},
 {"ticker":"COHR","company":"Coherent","date":"2026-12-22","category":"Sector","impact":"Negative",
  "headline":"Coherent caught in the optical / AI-trade selloff",
  "detail":"Fell with the photonics group (~-10% on the week) on AI-capex funding worries and China export-curb concerns, though it has generally held up better than smaller optical peers.",
  "url":"https://stocktwits.com/news-articles/markets/equity/aaoi-lite-cohr-extend-sell-off-overnight-ai-funding-fears-hit-optical-networking-trade-but-retail-bulls-eye-rebound/cZxBTiyRB8D"},
 {"ticker":"SNDK","company":"Sandisk","date":"2026-12-02","category":"Sector","impact":"Negative",
  "headline":"Sandisk falls on China chip-diversion testimony",
  "detail":"Nvidia's CEO acknowledged in congressional testimony that some chips had been diverted to China; memory and optical names sold off. Down ~9% on the week.",
  "url":"https://stocktwits.com/news-articles/markets/equity/aaoi-lite-cohr-extend-sell-off-overnight-ai-funding-fears-hit-optical-networking-trade-but-retail-bulls-eye-rebound/cZxBTiyRB8D"},
 {"ticker":"DUKR","company":"Duke Robotics","date":"2026-12-24","category":"Speculative","impact":"Mixed",
  "headline":"No company news identified; micro-cap volatility",
  "detail":"Down ~16% on the week on roughly double average volume. No disclosed catalyst was found in a news search; the move appears driven by low-float / speculative trading.",
  "url":""},
 {"ticker":"VENU","company":"Venu Holding","date":"2026-12-24","category":"Speculative","impact":"Mixed",
  "headline":"Sharp weekly swing with no clear catalyst",
  "detail":"Up ~18% over five sessions but down ~11% on the month; no major disclosed news surfaced in search — consistent with low-float volatility.",
  "url":""},
]

json.dump(movers, open(os.path.join(HERE, "movers.json"), "w"))
json.dump(news, open(os.path.join(HERE, "news.json"), "w"))
print("movers rows:", len(movers), "| news rows:", len(news))
print("movers file bytes:", os.path.getsize(os.path.join(HERE,"movers.json")))
print("sample:", json.dumps(movers[0]))

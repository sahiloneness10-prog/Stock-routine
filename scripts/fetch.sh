#!/usr/bin/env bash
# Fetch 3 months of daily OHLCV for every watchlist ticker from Yahoo Finance.
# Usage: bash scripts/fetch.sh   (writes scripts/raw/<TICKER>.json)
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p raw && rm -f raw/*.json
fetch() {
  local t="$1"
  local enc; enc=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$t")
  curl -s -m 30 -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64)" \
    "https://query1.finance.yahoo.com/v8/finance/chart/${enc}?range=3mo&interval=1d" \
    -o "raw/${t}.json"
}
export -f fetch
xargs -P 10 -I {} bash -c 'fetch "$@"' _ {} < tickers.txt
echo "Fetched $(ls raw | wc -l) symbols into scripts/raw/"

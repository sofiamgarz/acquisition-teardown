"""Latest share prices, cached with the date they were read."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range=5d&interval=1d"


@dataclass(frozen=True)
class Quote:
    ticker: str
    price: float
    as_of: str  # ISO date of the last trade


def parse_chart(ticker: str, payload: dict) -> Quote | None:
    try:
        meta = payload["chart"]["result"][0]["meta"]
        price = float(meta["regularMarketPrice"])
        as_of = datetime.fromtimestamp(int(meta["regularMarketTime"]), UTC).date().isoformat()
    except (KeyError, IndexError, TypeError, ValueError):
        return None
    return Quote(ticker, price, as_of) if price > 0 else None


def _fetch(ticker: str) -> dict | None:
    url = CHART_URL.format(ticker=ticker.replace(".", "-"))
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read())
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return None
    finally:
        time.sleep(0.1)


def load_quotes(tickers: list[str], path: Path, *, refresh: bool = False) -> dict[str, Quote]:
    """Quotes for `tickers`; a ticker with no quote (delisted, acquired) is left out."""
    cache: dict[str, list | None] = json.loads(path.read_text()) if path.exists() else {}
    for ticker in tickers:
        if ticker in cache and not refresh:
            continue
        payload = _fetch(ticker)
        quote = parse_chart(ticker, payload) if payload else None
        cache[ticker] = [quote.price, quote.as_of] if quote else None
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(cache, indent=0))
    return {t: Quote(t, *cache[t]) for t in tickers if cache.get(t)}

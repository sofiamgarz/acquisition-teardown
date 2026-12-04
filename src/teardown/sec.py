"""Download SEC data (company facts, frames, submissions) with an on-disk cache.

The SEC asks automated clients to identify themselves in the User-Agent header,
so the value comes from the SEC_USER_AGENT environment variable.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

COMPANY_FACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
FRAME_URL = "https://data.sec.gov/api/xbrl/frames/{taxonomy}/{concept}/{unit}/{period}.json"
SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik:010d}.json"
TICKERS_URL = "https://www.sec.gov/files/company_tickers_exchange.json"
DEFAULT_USER_AGENT = "acquisition-teardown research tool"


def cache_path(cache_dir: Path, cik: int) -> Path:
    return cache_dir / f"CIK{cik:010d}.json"


def fetch_json(url: str, *, user_agent: str | None = None):
    """GET a JSON document without caching. Returns None for a 404."""
    agent = user_agent or os.environ.get("SEC_USER_AGENT", DEFAULT_USER_AGENT)
    request = urllib.request.Request(url, headers={"User-Agent": agent})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as err:
        if err.code == 404:
            return None
        if err.code == 403:
            raise RuntimeError(
                "SEC refused the request. Set SEC_USER_AGENT to a name and contact email, "
                'e.g. export SEC_USER_AGENT="Jane Doe jane@example.com"'
            ) from err
        raise
    finally:
        time.sleep(0.12)  # stay under the SEC limit of 10 requests per second


def get_json(url: str, path: Path, *, refresh: bool = False, user_agent: str | None = None):
    """GET a JSON document once and keep it at `path` (a 404 is cached as null)."""
    if path.exists() and not refresh:
        return json.loads(path.read_text())
    data = fetch_json(url, user_agent=user_agent)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))
    return data


def load_company_facts(
    cik: int,
    cache_dir: Path,
    *,
    refresh: bool = False,
    user_agent: str | None = None,
) -> dict:
    """Return the company-facts document for `cik`, downloading it only when needed."""
    return get_json(
        COMPANY_FACTS_URL.format(cik=cik),
        cache_path(cache_dir, cik),
        refresh=refresh,
        user_agent=user_agent,
    )

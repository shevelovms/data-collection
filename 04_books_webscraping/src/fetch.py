import time
from typing import Optional
import requests
import requests_cache
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from .config import HEADERS, RATE_LIMIT_SECONDS, REQUESTS_CACHE_NAME, REQUESTS_CACHE_EXPIRE_SECS

# Install cache
requests_cache.install_cache(REQUESTS_CACHE_NAME, expire_after=REQUESTS_CACHE_EXPIRE_SECS)

# Build a resilient Session with retries/backoff
def _build_session() -> requests.Session:
    s = requests.Session()
    retry = Retry(
        total=5,                 # up to 5 total tries
        connect=5,               # retry on connection/DNS errors
        read=5,
        backoff_factor=0.6,      # 0.6, 1.2, 2.4, 4.8, ...
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET", "HEAD"),
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry)
    s.mount("http://", adapter)
    s.mount("https://", adapter)
    return s

_session = _build_session()

def get(url: str, *, timeout: int = 20) -> Optional[requests.Response]:
    """
    Polite GET with caching, retries, and a tiny delay.
    Returns Response or None on failure.
    """
    try:
        resp = _session.get(url, headers=HEADERS, timeout=timeout)
        # Set sane decoding
        resp.encoding = resp.encoding or "utf-8"
        if getattr(resp, "encoding", "").lower() in ("iso-8859-1", "latin-1"):
            resp.encoding = "utf-8"

        # Only sleep if it's a real network request (not from cache)
        if not getattr(resp, "from_cache", False):
            time.sleep(RATE_LIMIT_SECONDS)

        # Raise for 4xx/5xx (so Retry kicks in for status_forcelist)
        if 400 <= resp.status_code < 600:
            resp.raise_for_status()

        return resp
    except requests.RequestException as e:
        print(f"[fetch] Error fetching {url}: {e}")
        return None


"""Plain download helper (Python standard library only).

fetch(url, max_time) returns (status code as text, final address, body as text). A refused or failed request returns its code
(or "000") and an empty body; the caller decides whether to try again.
"""
import urllib.error
import urllib.request

HEADERS = {"User-Agent": "improvement-rebuild/1.0 (python urllib)", "Accept": "application/json"}


def fetch(url, max_time=180):
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=max_time) as r:
            return str(r.status), r.geturl(), r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return str(e.code), url, ""
    except (urllib.error.URLError, TimeoutError, OSError):
        return "000", url, ""


def total_count(url, max_time=60):
    """The registry's X-Total header for a search address."""
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=max_time) as r:
        return int(r.headers["X-Total"])

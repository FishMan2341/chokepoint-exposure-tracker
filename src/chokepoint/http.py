"""One polite HTTP helper: generic User-Agent, a minimum gap between calls, bounded retries."""
import time

import requests

from .config import USER_AGENT


class NotFound(RuntimeError):
    """The server answered that this document does not exist (HTTP 404)."""


_last_call: dict[str, float] = {}


def get(url: str, *, params=None, gap: float = 0.25, tries: int = 4, timeout: int = 90,
        backoff: float = 5) -> requests.Response:
    host = url.split("/")[2]
    error: Exception | None = None
    for attempt in range(tries):
        wait = _last_call.get(host, 0) + gap - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        _last_call[host] = time.monotonic()
        try:
            response = requests.get(url, params=params, headers={"User-Agent": USER_AGENT}, timeout=timeout)
        except requests.RequestException as exc:
            error = exc
        else:
            if response.status_code == 200:
                return response
            if response.status_code == 404:
                raise NotFound(f"HTTP 404 for {url}")
            error = RuntimeError(f"HTTP {response.status_code} for {response.url}")
            if response.status_code in (401, 403):
                break  # a refusal is an answer, not something to retry
        time.sleep(backoff * (attempt + 1))
    raise RuntimeError(f"Could not fetch {url}: {error}")

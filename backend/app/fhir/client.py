"""Thin FHIR R4 client: read, search, and Bundle paging.

Callers pass the access token in; this module never reads or stores tokens
itself, so the session remains the only place they live.
"""

from collections.abc import Iterator
from typing import Any
from urllib.parse import urljoin, urlsplit

import requests

DEFAULT_TIMEOUT = 15  # seconds


class FhirClient:
    def __init__(self, base_url: str, access_token: str, session: requests.Session | None = None):
        self.base_url = base_url.rstrip("/")
        self.http = session or requests.Session()
        self.http.headers.update(
            {
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/fhir+json",
            }
        )

    def read(self, resource_type: str, resource_id: str) -> dict[str, Any]:
        """GET {base}/{type}/{id}."""
        resp = self.http.get(f"{self.base_url}/{resource_type}/{resource_id}", timeout=DEFAULT_TIMEOUT)
        resp.raise_for_status()
        return resp.json()

    def search(self, resource_type: str, params: dict[str, str]) -> Iterator[dict[str, Any]]:
        """Yield every matching resource across all pages of the search Bundle.

        FHIR R4 search (https://hl7.org/fhir/R4/http.html#paging): a server may
        split results across pages; the next page URL is in
        Bundle.link where relation == "next". One page is never assumed complete.
        """
        resp = self.http.get(f"{self.base_url}/{resource_type}", params=params, timeout=DEFAULT_TIMEOUT)
        while True:
            resp.raise_for_status()
            bundle = resp.json()

            # "entry" is omitted, not empty, when a page has no results.
            for entry in bundle.get("entry", []):
                yield entry["resource"]

            next_url = self._next_page_url(bundle)
            if next_url is None:
                return
            # The next URL already carries the search params, so none are passed.
            resp = self.http.get(next_url, timeout=DEFAULT_TIMEOUT)

    def _next_page_url(self, bundle: dict[str, Any]) -> str | None:
        """Return the Bundle's next-page URL, or None on the last page.

        Every request carries the access token, so a next link that leaves the
        FHIR server's origin is refused (docs/decisions.md 009).
        """
        for link in bundle.get("link", []):
            if link.get("relation") == "next":
                url = urljoin(f"{self.base_url}/", link["url"])
                if urlsplit(url)[:2] != urlsplit(self.base_url)[:2]:  # (scheme, host:port)
                    raise ValueError("FHIR server returned a next-page link on a different origin")
                return url
        return None

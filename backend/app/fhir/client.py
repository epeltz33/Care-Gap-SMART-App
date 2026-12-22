"""Thin FHIR R4 client: read, search, and Bundle paging.

Callers pass the access token in; this module never reads or stores tokens
itself, so the session remains the only place they live.
"""

from typing import Any
from collections.abc import Iterator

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
        resp.raise_for_status()
        bundle = resp.json()
        for entry in bundle['entry']: # yield each entry's resource from this bundle
            yield entry['resource']
        while 'next' in bundle['link']: # follow the "next" link page by page until there is none
            resp = self.http.get(bundle['link']['next']['url'], timeout=DEFAULT_TIMEOUT)
            resp.raise_for_status()
            bundle = resp.json()
            for entry in bundle['entry']:
                yield entry['resource']
        raise NotImplementedError

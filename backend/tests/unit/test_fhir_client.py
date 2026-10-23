from unittest.mock import MagicMock

from app.fhir.client import FhirClient


def _bundle(ids, next_url=None):
    links = [{"relation": "self", "url": "x"}]
    if next_url:
        links.append({"relation": "next", "url": next_url})
    return {
        "resourceType": "Bundle",
        "link": links,
        "entry": [{"resource": {"resourceType": "Observation", "id": i}} for i in ids],
    }


def _client_with_pages(*pages):
    http = MagicMock()
    http.headers = {}
    responses = []
    for page in pages:
        r = MagicMock()
        r.json.return_value = page
        responses.append(r)
    http.get.side_effect = responses
    return FhirClient("https://fhir.example/r4", "tok", session=http)


def test_search_follows_next_links():
    client = _client_with_pages(
        _bundle(["a", "b"], next_url="https://fhir.example/r4?page=2"),
        _bundle(["c"]),
    )
    ids = [r["id"] for r in client.search("Observation", {"patient": "123"})]
    assert ids == ["a", "b", "c"]


def test_search_handles_bundle_without_entries():
    client = _client_with_pages({"resourceType": "Bundle", "link": []})
    assert list(client.search("Observation", {"patient": "123"})) == []

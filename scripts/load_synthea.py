"""Load Synthea FHIR bundles into a local HAPI FHIR server.

Usage: python scripts/load_synthea.py ./synthea-output [--base http://localhost:8080/fhir]

Synthea writes shared hospital/practitioner bundles that patient bundles
reference, so those load first. Synthetic data only.
"""

import argparse
import json
import sys
from pathlib import Path

import requests


def ordered_bundles(directory: Path) -> list[Path]:
    files = sorted(directory.rglob("*.json"))
    shared = [f for f in files if f.name.startswith(("hospitalInformation", "practitionerInformation"))]
    return shared + [f for f in files if f not in shared]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--base", default="http://localhost:8080/fhir")
    args = parser.parse_args()

    failures = 0
    for path in ordered_bundles(args.directory):
        bundle = json.loads(path.read_text())
        resp = requests.post(
            args.base,
            json=bundle,
            headers={"Content-Type": "application/fhir+json"},
            timeout=120,
        )
        ok = resp.status_code < 300
        failures += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {resp.status_code} {path.name}")

    print(f"done, {failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

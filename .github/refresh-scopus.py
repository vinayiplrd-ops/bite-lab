"""Refresh only the three Scopus figures on the BITE LAB homepage."""

import http.client
import json
import os
import re
import sys
from contextlib import closing
from pathlib import Path

AUTHOR_ID = "57191253138"
HOMEPAGE = Path(__file__).resolve().parents[1] / "index.html"


def fetch_metrics(api_key, institution_token):
    headers = {"Accept": "application/json", "X-ELS-APIKey": api_key}
    if institution_token:
        headers["X-ELS-Insttoken"] = institution_token

    with closing(http.client.HTTPSConnection("api.elsevier.com", timeout=20)) as connection:
        connection.request("GET", f"/content/author/author_id/{AUTHOR_ID}?view=METRICS",
                           headers=headers)
        with connection.getresponse() as response:
            if response.status != 200:
                raise RuntimeError(f"Scopus returned HTTP {response.status}.")
            payload = json.load(response)

    profiles = payload["author-retrieval-response"]
    if not isinstance(profiles, list) or len(profiles) != 1:
        raise ValueError("Expected one Scopus author profile.")
    profile = profiles[0]
    core = profile["coredata"]
    if core["dc:identifier"] != f"AUTHOR_ID:{AUTHOR_ID}":
        raise ValueError("Unexpected Scopus author identifier.")

    values = {
        "Scopus documents": core["document-count"],
        "Scopus citations": core["citation-count"],
        "Scopus h-index": profile["h-index"],
    }
    metrics = {}
    for label, value in values.items():
        if type(value) not in (int, str) or not re.fullmatch(r"[0-9]{1,12}", str(value)):
            raise ValueError("Invalid Scopus metric value.")
        metrics[label] = int(value)
    return metrics


def update_homepage(metrics):
    original = HOMEPAGE.read_bytes()
    updated = original
    for label, value in metrics.items():
        pattern = rb"(<b>)[0-9,]+(</b><span>" + re.escape(label.encode()) + rb"</span>)"
        formatted = f"{value:,}".encode()
        updated, count = re.subn(
            pattern, lambda match: match[1] + formatted + match[2], updated
        )
        if count != 1:
            raise ValueError(f"Expected a single {label} counter in index.html.")

    if updated == original:
        return False
    HOMEPAGE.write_bytes(updated)
    return True


def main():
    api_key = os.environ.get("SCOPUS_API_KEY", "").strip()
    if not api_key:
        print("Set the SCOPUS_API_KEY repository secret to refresh Scopus metrics.", file=sys.stderr)
        return 1

    try:
        metrics = fetch_metrics(api_key, os.environ.get("SCOPUS_INST_TOKEN", "").strip())
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return 1
    except (OSError, http.client.HTTPException, KeyError, TypeError, ValueError):
        print("Scopus request failed or returned invalid metrics.", file=sys.stderr)
        return 1

    try:
        changed = update_homepage(metrics)
    except OSError:
        print("Could not read or write index.html.", file=sys.stderr)
        return 1
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1

    print("Updated the three Scopus metrics." if changed else "Scopus metrics are already current.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

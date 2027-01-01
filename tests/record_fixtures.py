"""Re-record the fixtures in tests/fixtures from the live sources.

    python tests/record_fixtures.py

Needs network access. The tests themselves never do. Responses are stored as
received. Yahoo is never recorded: its terms do not allow sharing the data, so
the tests use the made-up company in tests/made_up.py.
"""

from __future__ import annotations

import json
import re
import sys
from collections.abc import Mapping
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bursakit import policy
from bursakit.sources import BNM, DataGovMy
from tests.replay import FIXTURES, request_key


def record_http() -> None:
    folder = FIXTURES / "http"
    folder.mkdir(parents=True, exist_ok=True)
    index: dict[str, str] = {}
    live = policy.transport

    def recording(
        url: str, params: Mapping[str, str], headers: Mapping[str, str], timeout: float
    ) -> policy.Response:
        reply = live(url, params, headers, timeout)
        key = request_key(url, params)
        slug = re.sub(r"[^A-Za-z0-9]+", "_", key.split("://", 1)[1]).strip("_")[:120]
        (folder / f"{slug}.json").write_text(
            json.dumps({"status": reply.status, "body": reply.body}, indent=1), "utf-8"
        )
        index[key] = f"{slug}.json"
        print("recorded", key)
        return reply

    policy.transport = recording
    try:
        BNM().opr(date(2023, 1, 1), date(2024, 12, 31))
        BNM().fx("USD", date(2024, 1, 1), date(2024, 2, 29))
        BNM().fx("JPY", date(2024, 1, 1), date(2024, 1, 31))
        DataGovMy().fx("USD", date(2024, 1, 1), date(2024, 2, 29))
        DataGovMy().fx("JPY", date(2024, 1, 1), date(2024, 1, 31))
    finally:
        policy.transport = live
    (folder / "index.json").write_text(json.dumps(index, indent=1, sort_keys=True), "utf-8")


if __name__ == "__main__":
    record_http()

"""Stand-ins for the real sources, so the test suite never touches the network."""

from __future__ import annotations

import json
from collections.abc import Mapping
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

from bursakit.errors import TickerNotFound
from bursakit.policy import Response
from tests import made_up

FIXTURES = Path(__file__).parent / "fixtures"


def request_key(url: str, params: Mapping[str, str]) -> str:
    query = "&".join(f"{name}={params[name]}" for name in sorted(params))
    return f"{url}?{query}" if query else url


class FixtureTransport:
    """Stands in for ``policy.transport``: serves responses from ``fixtures/http``."""

    def __init__(self) -> None:
        self.index: dict[str, str] = json.loads(
            (FIXTURES / "http" / "index.json").read_text("utf-8")
        )
        self.calls: list[str] = []
        #: Per-URL overrides, e.g. to simulate an outage: ``{key: Response(503, "")}``.
        self.overrides: dict[str, Response] = {}
        #: If set, every request to a host containing this text fails with it.
        self.fail_host: tuple[str, Response] | None = None

    def __call__(
        self, url: str, params: Mapping[str, str], headers: Mapping[str, str], timeout: float
    ) -> Response:
        key = request_key(url, params)
        self.calls.append(key)
        if self.fail_host and self.fail_host[0] in url:
            return self.fail_host[1]
        if key in self.overrides:
            return self.overrides[key]
        if key not in self.index:
            raise AssertionError(f"request was never recorded: {key}")
        saved = json.loads((FIXTURES / "http" / self.index[key]).read_text("utf-8"))
        return Response(saved["status"], saved["body"], saved.get("headers", {}))


class MadeUpYF:
    """Stands in for ``_yf.LiveYF``: serves the made-up company in ``made_up``."""

    def __init__(self) -> None:
        self.calls: list[tuple[Any, ...]] = []
        #: Multiply the prices, to simulate Yahoo restating history after a split.
        self.price_factor = 1.0

    def history(self, symbol: str, start: date | None, end: date | None) -> pd.DataFrame:
        self.calls.append(("history", symbol, start, end))
        if symbol != made_up.SYMBOL:
            raise TickerNotFound(symbol)
        frame = made_up.daily_bars()
        frame[["Open", "High", "Low", "Close", "Adj Close"]] *= self.price_factor
        if start is not None and end is not None:
            days = frame.index.tz_localize(None).normalize()
            frame = frame[(days >= pd.Timestamp(start)) & (days <= pd.Timestamp(end))]
        return frame

    def search(self, query: str) -> list[dict[str, Any]]:
        self.calls.append(("search", query))
        return made_up.SEARCHES[query]

    def screen(self, sector: str | None, offset: int, size: int) -> dict[str, Any]:
        self.calls.append(("screen", sector, offset, size))
        everything = [quote for quotes in made_up.LISTINGS.values() for quote in quotes]
        quotes = made_up.LISTINGS[sector] if sector else everything
        return {"total": len(quotes), "quotes": quotes[offset : offset + size]}

"""A made-up company for the tests. No real company, price, dividend or listing is in here.

Yahoo's terms do not allow sharing its data (see docs/source-terms.md), so the tests use
"Contoh Berhad" instead. Contoh is Malay for "example". The stock codes used here (1234, 1300
and 0500 to 0999) belonged to no Bursa company in January 2027.

Prices have every column yfinance returns. Listings and searches keep only a few fields.
The nightly live tests check the real thing.
"""

from __future__ import annotations

import random
from typing import Any

import pandas as pd

# ------------------------------------------------------------------- history

SYMBOL = "1234.KL"
#: Ex-date -> MYR per share.
DIVIDENDS = {"2023-03-15": 0.06, "2023-09-15": 0.05, "2024-03-15": 0.07, "2024-09-13": 0.05}
#: (month, day) without trading, so the history has gaps like a real one.
HOLIDAYS = {(1, 1), (5, 1), (8, 31), (12, 25)}


def closing_prices(days: int) -> list[float]:
    """Made-up closing prices in MYR, one per trading day, the same on every run."""
    rng = random.Random(1234)  # a fixed seed, so the tests can expect exact numbers
    price = 2.50
    prices: list[float] = []
    for _ in range(days):
        step = (rng.random() - 0.49) * 0.08  # up to ~4 sen/day with a slight upward drift
        price = round(max(0.05, price + step), 2)
        prices.append(price)
    return prices


def daily_bars() -> pd.DataFrame:
    """Two years of daily bars for the made-up company, as yfinance would return them."""
    weekdays = pd.bdate_range("2023-01-01", "2024-12-31", tz="Asia/Kuala_Lumpur")
    days = pd.DatetimeIndex([d for d in weekdays if (d.month, d.day) not in HOLIDAYS], name="Date")
    close = pd.Series(closing_prices(len(days)), index=days)
    opened = close.shift(fill_value=close.iloc[0])  # each day opens at the last close
    prices = pd.DataFrame(
        {
            "Open": opened,
            "High": opened.combine(close, max) + 0.01,
            "Low": opened.combine(close, min) - 0.01,
            "Close": close,
            "Adj Close": close * 0.9,  # dividend-adjusted: bursakit must never return this one
        }
    )
    bars = prices.astype("float32").astype("float64")  # Yahoo sends 32-bit prices: 2.4900000095
    bars["Volume"] = range(100_000, 100_000 + len(days))
    bars["Dividends"] = [DIVIDENDS.get(f"{day:%Y-%m-%d}", 0.0) for day in days]
    bars["Stock Splits"] = 0.0
    return bars


# ------------------------------------------------------------------ listings


def _listing(code: str, name: str, company: str | None) -> dict[str, Any]:
    return {
        "symbol": f"{code}.KL",
        "shortName": name,
        "longName": company,
        "exchange": "KLS",
        "quoteType": "EQUITY",
    }


def _numbered(number: int) -> dict[str, Any]:
    """A filler company, e.g. 0500 CONTOH500."""
    return _listing(f"{number:04d}", f"CONTOH{number}", f"Contoh {number} Berhad")


#: Yahoo's sector names, typed out so that a wrong name in bursakit fails a test.
SECTORS = (
    "Basic Materials", "Communication Services", "Consumer Cyclical", "Consumer Defensive",
    "Energy", "Financial Services", "Healthcare", "Industrials", "Real Estate", "Technology",
    "Utilities",
)  # fmt: skip

#: Screener answers by sector. Financial Services is long enough to need a second page.
LISTINGS = {
    sector: [_numbered(500 + 10 * i + n) for n in range(3)] for i, sector in enumerate(SECTORS)
}
LISTINGS["Financial Services"] += [
    _listing("1234", "CONTOH", "Contoh Berhad"),
    _listing("1234PA", "CONTOH-PA", None),  # a preference share; some have no long name
    *(_numbered(900 + n) for n in range(20)),
]

# -------------------------------------------------------------- name searches

#: Other exchanges and near misses come first, so only an exact Bursa match can win.
SEARCHES: dict[str, list[dict[str, Any]]] = {
    "CONTOH": [
        {"symbol": "CONTOH.SI", "shortname": "CONTOH", "quoteType": "EQUITY"},
        {"symbol": "1234PA.KL", "shortname": "CONTOH-PA", "quoteType": "EQUITY"},
        {"symbol": "1234.KL", "shortname": "CONTOH", "quoteType": "EQUITY"},
    ],
    "SAMPEL": [
        {"symbol": "SAMPEL.F", "shortname": "SAMPEL", "quoteType": "EQUITY"},
        {"symbol": "1300.KL", "shortname": "SAMPEL", "quoteType": "EQUITY"},
    ],
    "PUBLIC": [{"symbol": "XAMPLE1", "shortname": "Public Example Inc", "quoteType": "EQUITY"}],
    "NOTAREALCO": [],
}

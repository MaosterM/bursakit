from __future__ import annotations

from typing import Any

import pytest

import bursakit
from bursakit import router
from bursakit.errors import TickerNotFound
from bursakit.sources import Yahoo
from bursakit.tickers import Ticker, parse, resolve
from tests.conftest import Offline


@pytest.mark.parametrize(
    ("raw", "code"),
    [
        (1234, "1234"),
        ("1234", "1234"),
        ("1234.KL", "1234"),
        (" 1234.kl ", "1234"),
        (166, "0166"),
        ("166", "0166"),
        ("0166", "0166"),
        ("0820EA", "0820EA"),
        ("5235ss.kl", "5235SS"),
    ],
)
def test_codes_resolve_without_a_lookup(raw: object, code: str, offline: Offline) -> None:
    assert resolve(raw) == Ticker(code)
    assert offline.yf.calls == []


@pytest.mark.parametrize("raw", ["CONTOH", "99SMART", "", "12345678", 0, 10_000, True, None, 3.5])
def test_parse_returns_none_for_anything_that_is_not_a_code(raw: object) -> None:
    assert parse(raw) is None


def test_code_symbol_and_name_are_one_ticker() -> None:
    by_code, by_symbol, by_name = resolve(1234), resolve("1234.KL"), resolve("CONTOH")
    assert by_code.code == by_symbol.code == by_name.code == "1234"
    assert by_name.name == "CONTOH"
    assert by_name.symbol == "1234.KL"
    assert str(by_name) == "1234"
    assert resolve(by_name) is by_name
    assert bursakit.resolve("contoh") == by_name


def test_a_name_is_looked_up_once_then_cached(offline: Offline) -> None:
    resolve("Contoh")
    resolve("CONTOH")
    resolve("contoh.kl")
    assert offline.yf.calls == [("search", "CONTOH")]


@pytest.mark.parametrize("raw", ["NOTAREALCO", "PUBLIC", "", "!!", "A", "x" * 40, None, 3.5, -5])
def test_unknown_inputs_raise_ticker_not_found(raw: object) -> None:
    with pytest.raises(TickerNotFound) as caught:
        resolve(raw)
    assert caught.value.ticker == str(raw)
    assert isinstance(caught.value, LookupError)


def test_near_misses_are_offered_as_suggestions() -> None:
    class Stub:
        def search(self, query: str) -> list[dict[str, Any]]:
            return [
                {"symbol": "1234.KL", "shortname": "CONTOH"},
                {"symbol": "CONTOH.JK", "shortname": "Contoh Indonesia"},
                {"symbol": "1300.KL", "shortname": "SAMPEL"},
            ]

    router.register(Yahoo(Stub()))  # type: ignore[arg-type]
    with pytest.raises(TickerNotFound, match="did you mean CONTOH, SAMPEL") as caught:
        resolve("CONTO")
    assert caught.value.suggestions == ("CONTOH", "SAMPEL")

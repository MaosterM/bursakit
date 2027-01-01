# Changelog

## Unreleased

- Fixed: when `macro.fx()` fell back to Bank Negara Malaysia, it failed if the range included a
  month with no rates, such as a month that has just started. That month is now skipped and the
  others are returned.
- The README and the tests no longer contain real share prices, dividends or listings from
  Yahoo. The tests use a made-up company, so the source archive carries no Yahoo data either.

## 0.1.3 (2026-12-27)

- Fixed: asking for prices earlier than what is cached could return one series on two price
  bases after a split or bonus issue. Fetches of earlier history now overlap a week of
  stored rows too, and the ticker's history is refetched if they disagree.
- If that week has no stored rows to compare, for example during a trading halt, the history
  is refetched instead of being assumed unchanged.
- The quickstart notebook installs what it needs and opens in Google Colab from a README badge.

## 0.1.2 (2026-12-09)

- The command line prints the source's credit line and a link to its terms on stderr, as
  BNM's and data.gov.my's terms ask. CSV written to stdout or a file is unchanged.
- The cache uses SQLite's WAL mode, so a script can read while another process writes.
- Tested on Python 3.14, and against the lowest version of each dependency that
  `pyproject.toml` allows.
- The source archive no longer includes the README chart.

## 0.1.1 (2026-11-19)

First release on PyPI. No change to the library.

- `pip install bursakit` now works.
- README links point to GitHub, so they work on the PyPI page.
- Releases are built and uploaded to PyPI by GitHub Actions.
- README badges and a chart; a runnable example in `examples/quickstart.ipynb`.

## 0.1.0 (2026-11-18)

First release.

### Data

- `prices(ticker, start, end)`: daily open, high, low, close and volume, from Yahoo Finance.
- `dividends(ticker)`: ex-dates and amounts per share in MYR, from Yahoo Finance.
- `listings()`: Bursa codes with name, company and sector, from Yahoo Finance.
- `resolve(name)`: turns `1155`, `1155.KL` or `MAYBANK` into the same `Ticker`.
- `macro.opr()`: Overnight Policy Rate decisions, from the Bank Negara Malaysia Open API.
- `macro.fx(currency)`: MYR buy, sell and mid rates, from data.gov.my with BNM as the fallback.

### Behaviour

- One schema per data type. Every source's answer is checked against it before it is cached or
  returned, so column names and dtypes never depend on which source answered.
- Local SQLite cache. Past rows are kept and only the missing tail is fetched; today's rows,
  dividends, listings and lookups expire. A changed price history (a split or bonus issue) is
  detected and refetched. A failed refresh keeps what was stored.
- Requests to each source are spaced out and retried with backoff; waits of 5 s or more are
  logged on the `bursakit` logger.
- A price day with a missing value is dropped and logged instead of failing the whole range.
- `df.attrs` records the data type, source, required credit line and a link to the source's
  terms.
- `bursakit` command line tool for every function, with CSV output.

### Known limitations

- Yahoo Finance data is for personal, non-commercial use only and must not be redistributed.
  See [docs/source-terms.md](docs/source-terms.md).
- `listings()` leaves `market` (Main / ACE / LEAP) empty and uses Yahoo's sector names, not
  Bursa's.
- Prices and dividends are adjusted for splits and bonus issues by the source.

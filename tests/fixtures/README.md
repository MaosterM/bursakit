# Recorded responses

Recorded on 2026-11-16 by `python tests/record_fixtures.py`. The test suite replays
these and never opens a network connection.

`http/` holds BNM and data.gov.my response bodies exactly as received. `index.json`
maps each request URL to its file.

Source: Bank Negara Malaysia ([terms](https://www.bnm.gov.my/terms-of-use-bnm-datasets)), and
Bank Negara Malaysia via data.gov.my ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).

There is no Yahoo data here, because Yahoo's terms do not allow sharing it. The tests use the
made-up company in `tests/made_up.py` instead.

Re-record when a source changes shape, then update any test that asserts a recorded value.

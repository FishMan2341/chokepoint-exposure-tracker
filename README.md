# Chokepoint Exposure Tracker

**[See it live](https://fishman2341.github.io/chokepoint-exposure-tracker/)**

**Result: null.** Companies with higher scores tended to do better in the first five trading days of the 2026 Hormuz closure
(rank correlation 0.55, 40 companies), but not by enough to rule out chance (p = 0.079). Ranking companies by their usual link to
oil prices did as well. See the [results](docs/results.md). The [method](docs/methodology.md) was fixed before any stock
returns were examined.

## What it does

Combines daily ship transit data for maritime chokepoints (Suez, Hormuz and
others) with what public companies disclose about those routes in their SEC
10-K filings, then scores 40 companies' exposure to the 2026 closure of the
Strait of Hormuz. Few filings name the strait, so the score mostly reflects
Gulf operations and dependence on energy and freight prices.

## The question

Does a company's disclosed exposure to a chokepoint help explain how its stock
behaved during a real disruption there?

## Who it is for

Finance recruiters, small investors and importers.

## Data sources

- [IMF PortWatch](https://portwatch.imf.org/): daily transit calls through maritime chokepoints
- [SEC EDGAR](https://www.sec.gov/edgar): 10-K filings
- Yahoo Finance: daily stock prices. Raw price files are not stored in this repository

## Run it

```
pip install -e ".[dev]"
python -m chokepoint.build      # transits, filings and scores
python -m chokepoint.returns    # the returns test
pytest
```

## Layout

| Path | Contents |
| --- | --- |
| `src/chokepoint/` | Python package |
| `tests/` | Tests |
| `data/` | Data files |
| `docs/` | Documentation |
| `site/` | Website. `python site/generator/build.py` rebuilds its pages and data from `data/processed/` |

## License

[MIT](LICENSE)

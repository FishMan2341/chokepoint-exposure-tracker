# Chokepoint Exposure Tracker

**Status: in development.** No results are published yet. The [method](docs/methodology.md) was fixed before any
stock returns were examined.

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
- Daily stock prices: raw price files are not stored in this repository

## Layout

| Path | Contents |
| --- | --- |
| `src/chokepoint/` | Python package |
| `tests/` | Tests |
| `data/` | Data files |
| `docs/` | Documentation |
| `site/` | Website |

## License

[MIT](LICENSE)

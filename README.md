# Chokepoint Exposure Tracker

**Status: in development.** No results are published yet.

## What it does

Combines daily ship transit data for maritime chokepoints (Suez, Hormuz and
others) with what public companies disclose about those routes in their SEC
10-K filings, then scores each company's exposure.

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

# Data dictionary

Rebuild everything with `python -m chokepoint.build`. The first run takes about 20 minutes, mostly waiting between
downloads. Later runs use the copies in `data/raw/`, which is not committed.

## data/processed (written by the build)

**transits_daily.csv**, one row per series per day

| Column | Meaning |
|---|---|
| date, series, corridor | day (UTC), PortWatch name, and the chokepoint it belongs to |
| n_total, n_tanker, n_container | ships that day |
| est_trade_tonnes | PortWatch's modelled cargo estimate |
| n_total_7d | average of the last 7 days |
| expected_7d, ratio | our baseline, and n_total_7d divided by it; blank in the first year or so and for the Cape of Good Hope |
| disrupted | True during a detected disruption |

**disruptions.csv**, one row per disruption: series, start, end (blank if ongoing), ongoing, days, mean_ratio, min_ratio

**companies.csv**, one row per company: ticker, company, group, sic, cik, exchange_on_cover, revenue_fy2024_usd,
filing_date, fiscal_year_end, accession, filing_url (SEC), archive_url (copy that was read)

**companies_passed_over.csv**: companies the rule reached but skipped, with the reason

**evidence.csv**, one row per quote: ticker, chokepoint, question (route, footprint, price), points (1 or 2),
side (sells or buys, price rows only), quote, filing_date, accession, filing_url, archive_url

**scores.csv**, one row per company

| Column | Meaning |
|---|---|
| ticker, company, group | |
| route, footprint, price | 0 to 2 each, for Hormuz |
| price_side | sells, buys, both or blank |
| magnitude | sum of the three, 0 to 6 |
| direction | helped, hurt, mixed or unclear |
| signed_score | main predictor, -6 to 6 |
| net_score | alternative used in a robustness check |
| disclosure | named, indirect or silent |
| suez_red_sea_route, panama_route | 0 to 2, whether the filing names those routes |

**scores_second_coder.csv**: the same score columns from the blind second coder

**term_hits.csv**: number of sentences matching each search term, per company

## data/reference (inputs, not overwritten by a normal build)

- **evidence_coding.csv**: the hand coding. Edit this, then rebuild.
- **second_coder.csv**: the blind second coder's answers. `python -m chokepoint.agreement` prints the comparison.
- **company_candidates.csv**: from `--rescan-companies`, about 50 minutes. SEC metadata for 2,609 companies, from which the 40 were chosen. The tickers and exchanges
  are today's, so use companies.csv for listings at the time.

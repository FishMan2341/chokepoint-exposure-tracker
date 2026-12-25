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

## data/processed (written by the returns test)

Rebuild with `python -m chokepoint.returns`. It takes about two minutes the first time and needs the build's score files, which
must match the git tag `method-freeze`. Day 0 is 2 March 2026. Returns are fractions, so 0.05 means 5%. CAR is the cumulative
abnormal return defined in the [methodology](methodology.md#abnormal-return). Raw prices stay in `data/prices/`, not committed.

**returns_tests.csv**, one row per test

| Column | Meaning |
|---|---|
| section | main, key check or other |
| test | short name. `drop_group` appears 12 times, once per industry group left out |
| description | what was tested, in words |
| first_day, last_day | event window, in trading days from day 0 |
| n_companies | companies used. For `within_industry` this counts all 40; 31 are in groups whose scores differ and enter the correlation |
| correlation | Spearman rank correlation in the event window |
| p_value, sided | share of windows at least as extreme, counting the event itself; two-sided or one-sided |
| n_windows, n_windows_as_extreme | comparison windows, and how many matched or beat the event |

**returns_by_company.csv**, one row per company

| Column | Meaning |
|---|---|
| ticker, company, group, signed_score, magnitude, direction, disclosure | copied from scores.csv |
| car_0_4 | main CAR, days 0 to +4 |
| car_0_4_oil_adjusted | the same after also removing the usual response to oil |
| car_day0, car_0_9, car_m5_4, car_m20_m1 | CAR for day 0, days 0 to +9, -5 to +4 and -20 to -1 |
| raw_return_0_4 | plain total return over days 0 to +4, for context only |
| beta_spy | usual move for a 1% move in the S&P 500 fund |
| gamma_uso | usual move for a 1% move in the oil fund, with the market held fixed |
| reported_earnings | True if it filed an 8-K with Item 2.02 from 27 February to 6 March 2026 |

**returns_paths.csv**, one row per group per day, days -20 to +9, for the chart

| Column | Meaning |
|---|---|
| group_type, group | `direction` (helped, hurt, mixed, unclear) or `industry` |
| n_companies, day | companies averaged, and trading day |
| mean_car_from_day_m20 | average abnormal return added up from day -20 |
| mean_car_from_day_0 | the same line shifted to be 0 at the close of day -1 |

**returns_comparison_windows.csv**, one row per ordinary five-day window: first_day, then the correlation in that window for the
main test, `within_industry` and `beyond_oil`. Use it to draw the event against ordinary weeks.

## data/reference (inputs, not overwritten by a normal build)

- **evidence_coding.csv**: the coded quotes and points, written by an AI model using the [codebook](codebook.md). Edit this, then rebuild.
- **second_coder.csv**: the answers of the blind second coder, also an AI model. `python -m chokepoint.agreement` prints the comparison.
- **company_candidates.csv**: from `--rescan-companies`, about 50 minutes. SEC metadata for 2,609 companies, from which the 40 were chosen. The tickers and exchanges
  are today's, so use companies.csv for listings at the time.

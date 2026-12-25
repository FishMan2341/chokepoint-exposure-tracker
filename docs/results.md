# Results of the returns test

**Null result: no reliable link found.** Companies with higher scores did tend to do better in the first five trading days
of the Hormuz closure (rank correlation 0.55, 40 companies), but ordinary weeks produced a link that strong often enough
that we cannot rule out chance (p = 0.079, and the bar set in advance was 0.05).

The test was run on 24 December 2026, exactly as fixed in the [methodology](methodology.md#the-returns-test). Every
planned result is below.

## The main test

| | |
|---|---|
| Question | Did companies the score called "helped" beat those it called "hurt"? |
| Measure | Spearman correlation of the signed score with the abnormal return, 2 to 6 March 2026 |
| Companies | 40, none dropped |
| Correlation | **0.549** |
| P-value | **0.079** |

An abnormal return is what a share did beyond what its usual link to the S&P 500 would predict.

**Why a correlation of 0.55 is not enough.** Shares in one industry move together, and the score mostly sorts companies by
industry. So in any week when oil shares and airline shares part ways, the score looks clever, war or no war. We measured
the same correlation in 226 ordinary five-day windows from the year before. In 17 of them it was at least this strong,
in one direction or the other. That gives (1 + 17) / (1 + 226) = 0.079. A textbook formula would treat the companies as
independent and call this result highly significant, which would be wrong.

## The two key checks

These limit what a positive result could claim. The main result is null, so they cannot rescue it. Both failed anyway.

| Check | Companies | Correlation | P-value |
|---|---|---|---|
| Within industry: does the score sort companies inside the same industry? | 31 | 0.326 | 0.23 |
| Beyond oil: does it work after removing each company's usual response to oil? | 40 | -0.123 | 0.66 |

After the oil adjustment the link is gone. One caution: USO, the oil fund used for the adjustment, rose 33% in the five days. The
adjustment assumes that companies respond to a jump that large in the same proportion as to normal oil moves. Oil producers did
not, so their adjusted returns are strongly negative.

## The other checks

None of these can replace the main result. P-values are not adjusted for the number of checks. The log entry made before the
run warned that one or two of these 25 could fall below 0.05 by luck. Two did, marked with *.

| Check | Companies | Correlation | P-value |
|---|---|---|---|
| Day 0 only | 40 | 0.588 | 0.056 |
| Days 0 to +9 | 40 | 0.460 | 0.19 |
| Days -5 to +4 | 40 | 0.617 | 0.045 * |
| Early reaction, days -20 to -1 | 40 | 0.186 | 0.58 |
| Net score | 40 | 0.338 | 0.29 |
| Second coder's scores | 40 | 0.377 | 0.22 |
| Scores before the pre-test review (Linde -3) | 40 | 0.543 | 0.079 |
| Domestic gas counted | 40 | 0.509 | 0.13 |
| Without the 3 silent companies | 37 | 0.558 | 0.11 |
| Without the 17 companies scored 0 | 23 | 0.566 | 0.19 |
| Oil sensitivity in place of the score | 40 | 0.565 | 0.20 |
| Magnitude against the size of the move (one-sided) | 40 | 0.111 | 0.46 |
| Without the 2 companies reporting earnings (Venture Global, Tidewater) | 38 | 0.513 | 0.097 |

Leaving out one industry group at a time:

| Left out | Companies | Correlation | P-value |
|---|---|---|---|
| Integrated oil and refining | 37 | 0.541 | 0.088 |
| Oil and gas producers | 37 | 0.528 | 0.093 |
| Oilfield services | 37 | 0.587 | 0.066 |
| Gas pipelines | 37 | 0.506 | 0.13 |
| LNG export and gas distribution | 37 | 0.496 | 0.14 |
| Freight shipping | 33 | 0.728 | 0.022 * |
| Chemicals and plastics | 37 | 0.572 | 0.070 |
| Fertilizer and crop inputs | 37 | 0.526 | 0.097 |
| Airlines | 37 | 0.470 | 0.097 |
| Parcel, trucking and logistics | 37 | 0.528 | 0.11 |
| Apparel and footwear | 37 | 0.537 | 0.070 |
| Control: health insurers | 37 | 0.558 | 0.088 |

What they show:

- **A simple oil measure did as well as reading filings.** Ranking companies by how their shares usually move with oil gave 0.565,
  against 0.549 for the score. It took no reading at all.
- **The coding matters.** The blind second coder's scores gave a weaker link, 0.377.
- **The magnitude score did not predict the size of moves** in either direction.
- **Leaving out freight shippers makes the link look stronger, but it is no rescue.** Shipping is the industry closest to the
  question, and it is where the score did worst.

## Before the event: days -20 to -1

There is no reliable sign that the score's pattern was already in prices before the war (correlation 0.186, p = 0.58).
Shares did move, just not in the order the score predicts. From 30 January to 27 February, 37 of the 40 companies beat what the
market model expected, by 10 percentage points on average. The "hurt" group gained too (8 points, against 10 for "helped").

That breadth is unusual: no 20-day window inside the comparison year had more than 35 of 40. It was checked for a calculation error
and is a market rotation instead. Investors were leaving large technology shares, which weigh heavily in the S&P 500, for the kinds of
company studied here. Over the same days the S&P 500 fund (SPY) lost 1.2% and the technology sector fund (XLK) lost 5.5%, while the
sector funds for energy (XLE), consumer staples (XLP), industrials (XLI) and materials (XLB) gained 10.7%, 9.6%, 6.8% and 6.8%. None
of the 40 is a technology company. This does not affect the main test. These days are in neither the event window nor the days used to
fit normal returns, and a gain shared by every company does not change a rank correlation. This paragraph was added after the
results, as description.

## Where the score was right and wrong

This section is description, not a test. Returns are abnormal returns over days 0 to +4.

| Score says | Companies | Average |
|---|---|---|
| Helped | 9 | +7.2% |
| Mixed | 14 | +1.9% |
| Unclear | 3 | -3.6% |
| Hurt | 14 | -5.9% |

Of the 23 companies given a direction, 20 moved that way. That sounds better than it is, for the reason above: companies in one
industry share a score and move together, so these are not 20 separate successes.

**Right:** Venture Global (LNG exporter, score +2) +31.5%, CF Industries (fertilizer, +2) +16.0%, American Airlines (-3) -11.0%,
United Airlines (-3) -9.6%.

**Misses:**

- **International Seaways** has the highest score of all, +3, and is the only "helped" company whose filing earned points for
  naming the waterway. It fell 4.2%.
- **Genco**, a dry bulk shipper scored +2, fell 6.6%.
- **LyondellBasell** (+20.7%) and **Dow** (+12.2%) were scored 0 and were the second and fourth best of the 40. The rules call a
  company "mixed" when it has a Gulf presence and prices that cut both ways, and mixed counts as 0.
- **Kirby**, scored -2, rose 0.3%.
- **Elevance**, a health insurer in the control group, fell 9.0%. That was not about Hormuz: US regulators threatened to suspend
  enrollment in its Medicare plans ([STAT](https://www.statnews.com/2026/03/02/elevance-stock-cms-medicare-advantage-enrollment/)).

Venture Global's rise is not a clean success either. It reported earnings on day 0, the same day news spread that Qatar's gas exports
had stopped ([Trefis](https://www.trefis.com/stock/vg/articles/591986/venture-global-17-qatar-outage-ignites-scramble-earnings-validate/2026-03-03)). The plan's check without it and Tidewater gives a correlation of 0.513.

## Limits

- **Null does not mean zero.** With 40 related companies in one event, only a strong link can be detected. The result fits a real
  link that this test is too weak to confirm. It also fits no link beyond industry and oil.
- **One event, with a war attached.** The test cannot separate the closure from the war.
- **Hindsight.** The project was designed after the event, using AI models that may have seen later news. See the
  [methodology](methodology.md#limitations).
- **The p-value is approximate.** The 226 windows overlap, so they hold only about 46 separate weeks. Some had Gulf news of their
  own: windows in June 2025, around the war between Israel and Iran, are among the 17. The plan kept them on purpose.
- **One price source.** All prices come from Yahoo Finance. Two other free sites refused automated requests.

## How it was checked

The main test, both key checks and the early reaction were recomputed by a separate script that shares no code with the project. It
used a different fitting method and exact fractions for the ranks. All correlations and p-values matched to four decimals. Repeating
it with raw closes plus dividends, instead of Yahoo's adjusted prices, changed no result, and no company's return moved by more
than 0.03 percentage points. No stock split falls in the period. It reads the same Yahoo files, so it checks the arithmetic
and not the prices themselves.

## Files

`python -m chokepoint.returns` rebuilds the four `returns_*.csv` files in `data/processed/`. Columns are in the
[data dictionary](data_dictionary.md). Raw prices are not published.

This is a research exercise, not investment advice.

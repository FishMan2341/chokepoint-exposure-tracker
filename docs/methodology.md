# Methodology

Fixed on 24 December 2026, before any share price was downloaded or any return was calculated.
The git tag `method-freeze` marks this version. It shows that the method was published before any results. It cannot
show what the authors already knew, which is covered under [Limitations](#limitations).
If something here changes later, the change and its reason go in the log at the end.

## The question

When a shipping chokepoint is disrupted, which listed companies are exposed? And did a score built only from
documents filed beforehand line up with how their shares moved?

**What the score really measures.** Only 2 of the 40 companies name the strait or the Gulf waterway in a way that earned
points. For the rest, the score measures a disclosed presence in the Gulf region and a dependence on oil, gas, chemical,
fertilizer or freight prices. It should be described that way, not as measured dependence on the strait.

## The event

**Strait of Hormuz, 2026.** The war involving Iran, Israel and the United States began on Saturday 28 February 2026.
Iran's Revolutionary Guards warned ships off by radio that day and confirmed the closure on Monday 2 March, when tanker
traffic had effectively stopped. PortWatch counts 64 ships on 27 February, 57 on the 28th, 20 on 1 March and 4 on 2 March
([Maritime Executive](https://maritime-executive.com/article/tanker-traffic-in-hormuz-drops-to-zero-as-p-i-clubs-pull-war-risk-cover),
[Al Jazeera](https://www.aljazeera.com/economy/2026/3/3/maritime-insurers-cancel-war-risk-cover-in-gulf-will-it-spike-energy-cost),
[Wikipedia timeline](https://en.wikipedia.org/wiki/2026_Strait_of_Hormuz_crisis)).

- **Day 0 is Monday 2 March 2026**, the first US trading session after the start.
- **Filing cutoff is Friday 27 February 2026.** Nothing filed later is used.

Why this event and not the Red Sea:

| | Hormuz 2026 | Red Sea and Suez 2023-24 | Panama drought 2023-24 |
|---|---|---|---|
| Ships per day | 78 in February to 3 in March | Suez 77 in November to 42 in February | 32 in July to 20 in January |
| Speed | days | about ten weeks | months |
| One clear start date | yes | no: first attack, first carrier pause and first strikes are weeks apart | no |

An event study needs a date, and only Hormuz has one. The cost is that the closure came with a war, so the test
measures the closure and the war together. It cannot separate them.

The other two chokepoints are tracked in the transit data. For them we record only whether each filing names the
route. They get no full score, because no returns test here could check it.

## Transit data

Source: IMF PortWatch daily transit calls, January 2019 onward. These are ships counted from their own position
broadcasts, and cargo tonnage is an estimate modelled from ship size and draft.

A day is compared with what was expected:

> expected = seasonal level x trend

- Seasonal level: the median 7-day average within two weeks of the same date in the last three years.
- Trend: how the most recent 90 normal days compared with their own seasonal level, ignoring the last four weeks.
- Days already flagged as disrupted are left out, so a long closure does not become the new normal.
- Only past data is used on any day.

A disruption starts when the 7-day average stays below 70% of expected for 14 days. It ends after 28 days above 85%.
The thresholds are judgement calls. They find the four spells below. They deliberately miss short shocks such as the
six-day Ever Given blockage of March 2021. The baseline needs over a year of history, so early 2020 is not tested.

| Series | Start | End | Average level |
|---|---|---|---|
| Panama Canal | 8 Dec 2023 | 27 May 2024 | 74% of expected |
| Bab el-Mandeb | 31 Dec 2023 | ongoing | 37% |
| Suez Canal | 22 Jan 2024 | ongoing | 46% |
| Strait of Hormuz | 4 Mar 2026 | ongoing | 8% |

Dates lag the real start by a few days because a 7-day average is slow to fall. The event date therefore comes
from the news, and the detector confirms it. "Ongoing" is as of 20 December 2026.

**The event was partly expected.** Hormuz traffic ran about 50% above expected in the week before the war. Surges above
30% had happened before, so this alone proves little. But Iran reportedly closed part of the strait briefly in early February,
and war-risk insurance had become dearer
([Wikipedia timeline](https://en.wikipedia.org/wiki/2026_Strait_of_Hormuz_crisis)). Markets may have moved early too. So
days 0 to +4 capture only the part that was still a surprise. The plan reports days -20 to -1 separately, and fits normal
returns on days that end before them.

## Companies

The list comes from a rule, so no company was picked by name or by how its stock did.

1. Start with every company that reported at least $250 million of 2024 revenue in SEC structured data.
2. Sort into 12 industry groups by SEC industry code: 11 that could plausibly be hurt, helped or mixed, and
   health insurers as a low-exposure control.
3. In each group take the three largest by revenue whose own 10-K cover shows a NYSE or Nasdaq listing.
   The listing is read from the old filing because today's SEC data has lost companies that merged since.
4. Freight shipping keeps all seven eligible companies. It is the industry closest to the question, and few
   shippers file 10-Ks.

Result: 40 companies. This is above the original target of about 30, to give each group three members.

Exclusions:

- **Foreign companies that file 20-Fs.** Their reports follow a different form and timetable. This removes most
  listed tanker owners, such as Frontline and Scorpio, and so many of the likeliest winners.
- Cruise lines, which share a code with cargo shippers.
- Cheniere Energy Partners, already inside Cheniere Energy, and two Cheniere units with no listed shares.
- Dorian LPG, because its filing text was not available from our source.

## Evidence

For each company we read its last 10-K filed on or before the cutoff. Most cover 2025. Nine cover a
fiscal year that ended before November 2025, because of the company's calendar or because the newer 10-K came too late.

A keyword search finds candidate sentences. A reader then codes them with the [codebook](codebook.md). Each point
needs a quote, and the build stops unless every quote is in the filing word for word. Only spacing, quote marks
and dash styles are ignored.

## The score

Three questions, each worth 0 to 2:

1. **Route:** does the filing name the strait?
2. **Footprint:** does the company have sites, partners or sales in the Gulf?
3. **Price:** do its results depend on the price of something that moves through the strait?

> magnitude = route + footprint + price (0 to 6)

Direction is decided separately:

- **Helped:** it sells what becomes scarce and has nothing disclosed in the Gulf.
- **Hurt:** it buys what becomes scarce, or it has only a Gulf presence.
- **Mixed:** it has both, such as an oil producer with fields in Qatar.
- **Unclear:** the filing gives no direction.

> signed score = +magnitude if helped, -magnitude if hurt, 0 if mixed or unclear

The weights are equal because we have no evidence for any others, and fitting them to returns would defeat the test.

**Silence is not safety.** Each company is labelled `named`, `indirect` or `silent`. A silent company scores 0
because nothing was found, which is different from having no exposure. Only 2 of the 40 filings name Hormuz or the
Persian Gulf in a way that earned points, so most scores rest on indirect evidence.

### How repeatable is the coding?

A second coder worked blind from the same codebook and passages. Direction matched for 82% of companies.

| Question | Same code | Weighted kappa |
|---|---|---|
| Route | 98% | 0.79 |
| Footprint | 92% | 0.91 |
| Price | 75% | 0.62 |

These figures compare the two codings as first made. The pre-test review later corrected four answers, three of them to
the second coder's answer, so recomputing agreement now would flatter it. `python -m chokepoint.agreement` uses the
corrected codes and prints slightly higher numbers.

Price is the weakest: coders disagree about what counts as a "main driver". Both coders were AI models, so they may
share blind spots. A person should recode a sample.

## The returns test

This section is the plan. The test must follow it exactly. If something cannot be done as written, log the change and the
reason below **before** computing any return.

### Inputs

- **Scores:** `data/processed/scores.csv` as committed at the git tag `method-freeze`.
- **Prices:** Yahoo Finance daily closes adjusted for splits and dividends, for the 40 companies, SPY (a fund tracking
  the S&P 500) and USO (an oil fund). Raw prices stay out of the repository.
- **Missing companies:** if Yahoo has no usable history for a company, drop it, name it and do not replace it. Check
  that each ticker still belongs to the same company, because tickers get reused.
- **Days:** trading days are the days SPY traded. Day 0 is 2 March 2026. A day's return is its adjusted close divided by
  the previous trading day's, minus 1, so day 0 runs from Friday's close to Monday's close.

### Abnormal return

For each company, fit `return = alpha + beta x SPY return` by ordinary least squares on days -250 to -21
(3 March 2025 to 29 January 2026). At least 200 of those 230 days are required. The abnormal return is the actual return
minus the fitted one. The **CAR**, or cumulative abnormal return, is the sum over days 0 to +4 (2 to 6 March 2026). All
five days are required.

### Main test

**Statistic.** The Spearman rank correlation between `signed_score` and CAR across all companies. Ties get average ranks.
The prediction is a positive number.

**P-value.** All companies share one event date, so their returns move together and a textbook p-value would be too
small. Instead, compute the same correlation for each of the 226 five-day windows that fit inside days -250 to -21,
using the same fitted alphas and betas. A company missing a day in a window is left out of that window.

> p = (1 + number of windows whose correlation is at least as large in absolute value) / (1 + number of windows)

This asks whether the score lined up with returns more than it does in an ordinary week. The windows overlap, so 226 of
them hold only about 46 separate weeks and the p-value is approximate. In simulated data with no real link, this method
gave p below 0.05 about 5% of the time.

| Result | Conclusion |
|---|---|
| Positive, p below 0.05 | The score lined up with returns in this event. Then read the two key checks |
| p of 0.05 or more | Null result: no reliable link found |
| Negative, p below 0.05 | The score pointed the wrong way |

A null result is published with the same prominence. It would not prove that filings are useless. With 40 related
companies, only a strong link is detectable: even with independent companies, a correlation below about 0.31 would
not pass.

### Two key checks: is it more than an industry or oil label?

About 62% of the variation in the signed score is between industry groups, and 57 of the 91 points awarded come from the
price question. So a positive main result could just mean that airlines fell and oil producers rose. These two checks
are always reported beside the main result. They limit what may be claimed. They cannot rescue a null main result.

1. **Within industry.** Use only groups whose members have different signed scores (9 groups and 31 companies if no
   prices are missing). Subtract the group's average from each score and each CAR, round to 10 decimals so that ties
   stay ties, and take the Spearman correlation of all the differences together.
2. **Beyond oil.** Recompute abnormal returns with `return = alpha + beta x SPY return + gamma x USO return`, fitted on the
   same days, and repeat the main test. This removes each company's usual response to oil.

Both use the main test's window and p-value method, with the same steps applied to every comparison window.

| If the main result is positive with p below 0.05, and... | Then the most we may say is |
|---|---|
| both checks are positive with p below 0.05 | filings told us something beyond industry and oil sensitivity, in this one event |
| the within-industry check fails | the result is consistent with an industry label. We cannot say that reading each filing added anything |
| the oil check fails | the result is consistent with ordinary oil sensitivity |

If both fail, both statements apply. A failed check does not prove the simpler story, because these checks have less
power than the main test.

### Other checks

These are secondary. All are reported, and none can replace the main result or the key checks. Unless stated, each one
repeats the main test with one change. A window of L days has 231 - L comparison windows.

1. Other windows: day 0 only; days 0 to +9; days -5 to +4.
2. **Early reaction:** days -20 to -1 (30 January to 27 February 2026). If this is positive with p below 0.05, markets had
   started to move before day 0 and the main result misses that part. In simulations this 20-day version gave p below
   0.05 about 7% of the time, so treat a borderline value with care.
3. `net_score` in place of the signed score.
4. The second coder's signed scores, from `scores_second_coder.csv`.
5. The scores before the pre-test review (Linde -3 instead of -2).
6. Domestic gas counted as in the first codebook draft: CF Industries 0 instead of +2, and Atmos Energy -1 instead of 0.
7. Leave out the three silent companies. Then leave out every company with a signed score of 0.
8. Leave out each industry group in turn.
9. A simple rival: rank companies by gamma from the oil regression instead of by the score. If its correlation with the
   main CAR is at least as high as the score's, say that a simple oil measure did as well as reading filings.
10. Magnitude against the absolute size of CAR, which includes the mixed companies. The p-value is one-sided: count
    windows with a correlation at least as high, because this one is not centred on zero.
11. Leave out companies that filed an 8-K with Item 2.02 (earnings) from 27 February to 6 March 2026, using SEC filing lists.

## Limitations

- **One event.** Forty companies on one date is closer to one observation than to forty.
- **War and closure are bundled.** Defence, risk appetite and oil prices all moved for more reasons than shipping.
- **Hindsight.** The filings predate the event, but the project was designed in December 2026, when the closure and
  much of its aftermath were public. The AI model that wrote the codebook and did the coding may have seen news from
  after the event. The same goes for the AI model that reviewed the plan. Fixed rules and required quotes limit this.
  They do not remove it.
- **A small and coarse score.** Fourteen companies are mixed and three unclear, so 17 of 40 have a signed score of 0.
  A token Gulf office counts the same as a larger unsized presence.
- **The comparison year was not calm.** It includes the June 2025 war between Israel and Iran, so some "ordinary" weeks
  had a Gulf scare of their own. This makes the test harder to pass, not easier. We keep those weeks instead of choosing
  which to drop.
- **Filings are cautious.** Risk sections list many things that never matter and can omit things that do.
- **Large US filers only.** The results say little about small or foreign companies.
- **Transit counts miss ships that switch off their transponders**, which is more likely in a war zone.

This is a research exercise, not investment advice.

## Sources

- Transits: "Sources: UN Global Platform; IMF PortWatch (portwatch.imf.org)." Baselines and disruption flags are our
  own calculations. The [IMF terms](https://www.imf.org/en/about/copyright-and-terms) allow derived works with
  attribution, ask that changes be stated and require permission for commercial use. They also restrict automated bulk
  downloads, so the pipeline requests five series, once, and keeps a local copy.
- Filing lists, dates and revenue: SEC (data.sec.gov).
- Filing text: Internet Archive copies of the SEC documents. SEC's document site refuses automated requests that do not
  give contact details. Each row in `evidence.csv` links to both the SEC original and the copy that was read.

## Change log

**Pre-test review, 24 December 2026.** A second AI model reviewed the plan as a skeptical referee before it was first
published. No share price or return was looked at. It changed:

| Change | Reason |
|---|---|
| Four answers recoded: Phillips 66, EOG, Mosaic, Linde | They broke the codebook's own rules. Details in the [codebook](codebook.md). Only Linde's signed score moved, from -3 to -2 |
| Within-industry check promoted to a key check with its own p-value and fixed wording | Most of the score's variation is between industries. The old plan had no p-value for this check and no rule for reading it |
| "Beyond oil" check added | The old oil check compared two rankings but never tested whether the score added anything to oil |
| Days -20 to -1 added | The old early window, -5 to +4, mixed early reaction with the event itself |
| Price source, return formula, missing days, p-values for the other checks and the earnings-date source spelled out | They were left open, which would have let the tester choose |
| Two sensitivity checks added: scores before this review, and domestic gas counted | They show whether late coding decisions matter |
| What the score measures stated near the top | "Exposure to the strait" claimed more than the evidence shows |

Codebook changes made during coding are listed in the [codebook](codebook.md).

**Before the returns test was run, 24 December 2026.** Prices and SEC filing lists were downloaded and checked for
gaps, names and dates. The test code was written and tried on simulated data only. This entry was committed before any
return was calculated from the real prices.

- **No deviation from the plan was needed.** Yahoo has a price for all 40 companies, SPY and USO on every trading day
  from 20 February 2025 to 20 March 2026. Each ticker still carries the same company's name. No stock split falls in the period.
- **Day numbers match the plan:** day -250 is 3 March 2025, day -21 is 29 January 2026 and day +4 is 6 March 2026.
- **Earnings check (11):** two companies filed an 8-K with Item 2.02 in the window, Venture Global and Tidewater, both on 2 March.
- Details the plan left open, now settled:
  - Two correlations count as equal if they differ by less than 0.000000000001.
  - In check 9, gamma takes the score's place in the main test, so its p-value uses the same windows.
  - Check 8 is 12 separate tests, one per group left out.
  - P-values of the other checks are not adjusted for the number of checks. With 25 of them, one or two could fall below
    0.05 by luck.

**After the returns test was run, 24 December 2026.** The test was run as written. Nothing in the plan, scores or code that
computes the results changed after the first run, and every planned result is in [results.md](results.md). Two notes:

- Correction to the entry above: ExxonMobil's ticker now shows the name "ExxonMobil Holdings Corporation". SEC still lists
  the filer that wrote the scored 10-K, and XOM's prices have no gap in the period, so it was kept.
- Added after seeing the results, and labelled as description there: average returns by direction, the count of companies that
  moved the predicted way, and the list of misses. None of them is a test.

**Review after publication, 24 December 2026.** No score, window or test result changed. The text above this log is still as it was at
`method-freeze`, so two points in it are corrected here:

- **Transit counts after the first weeks are a minimum, not a measure of traffic.** The limitation above says that counts miss ships with
  transponders off. The gap became very large. PortWatch averages about 4 ships a day in September 2026, while Kpler's estimate of
  crude flows through the strait was [back at its pre-war level](https://www.cnbc.com/2026/09/30/iran-war-strait-hormuz-gulf-oil-fuel.html)
  by the end of that month. So "ongoing" and "8% of expected" describe ships that PortWatch could see, not oil or total traffic. The collapse
  in the first days of March is confirmed by other trackers, and it is all the returns test relies on.
- **"A reader then codes them"** means an AI model, as the section on repeatability says.
- Added to [results.md](results.md): why 37 of 40 companies beat the market model before the event.

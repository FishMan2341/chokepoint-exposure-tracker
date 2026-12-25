# Codebook

How a passage in a 10-K becomes points. The rules were written before any filing was coded.
Read only the filing. Do not use outside knowledge about the company, and do not look at share prices.

Every answer above 0 needs at least one quote, copied as one continuous passage with no "...".
When unsure between two levels, choose the lower one.

## Question 1: route (0 to 2), asked for each chokepoint

Does the filing name the waterway?

Names that count. Hormuz: Strait of Hormuz, Persian Gulf, Arabian Gulf. Suez / Red Sea: Suez, Red Sea,
Bab el-Mandeb, Gulf of Aden, Houthi attacks on shipping. Panama: Panama Canal.

- 0: not named.
- 1: named, but only as a general risk to trade, energy supply or the world economy.
- 2: named together with the company's own ships, cargo, suppliers, sites, sales or results.

## Question 2: footprint (0 to 2), Hormuz only

Does the company have sites, staff, joint ventures, sales or suppliers in the Gulf region?
Gulf states: Bahrain, Iran, Iraq, Kuwait, Oman, Qatar, Saudi Arabia, United Arab Emirates.

- 0: none disclosed. Places named only in a list of world risks, sanctions rules or market commentary score 0.
- 1: a presence is disclosed without its size, or only for "the Middle East" as a whole.
- 2: a presence is disclosed with a size: a revenue or asset figure, a production volume, or an ownership share.
  A combined region such as "Middle East & Asia" with a figure scores 1, because the Gulf part is unknown.

## Question 3: price (0 to 2), Hormuz only

Do the company's results depend on the price of something that moves through Hormuz, or that would be
repriced by a closure? That means crude oil, refined fuel, natural gas or LNG, NGLs, petrochemicals and
plastics, nitrogen, phosphate or sulfur, and ocean freight. United States pipeline gas (Henry Hub and
similar) does not count on its own, because it is priced inside North America.

- 0: no such dependence disclosed.
- 1: named as one factor among several.
- 2: described as a main driver of results, or given a number (a share of costs, or a stated sensitivity).
  A sensitivity table for a derivatives portfolio does not count, because it is not about the business itself.

Also record the side:

- `sells`: a higher price raises the company's revenue or margin. Oil service firms are `sells`
  if the filing says demand for their work rises with oil and gas prices.
- `buys`: a higher price raises its costs.

Quotes can point both ways, for example a tanker owner that earns freight rates and buys fuel. The side with
the higher points wins. If the two are level, the side is `both`.

## From answers to a score

- Magnitude = route + footprint + price, from 0 to 6.
- Direction:
  - `helped`: side is `sells` and footprint is 0.
  - `hurt`: side is `buys`, or there is a footprint and no price side.
  - `mixed`: side is `both`, or side is `sells` and there is a footprint.
  - `unclear`: only the route is named, or nothing is disclosed.
- Signed score = +magnitude if helped, -magnitude if hurt, 0 if mixed or unclear.
- Disclosure status: `named` (Hormuz is named), `indirect` (points only from footprint or price),
  `silent` (no points). Silent means unknown, not safe.

A second version, `net_score`, is kept for a robustness check. It is the price points (plus if `sells`, minus if
`buys`, zero if `both`) minus the footprint points, so mixed companies get a small number instead of zero.

## Changes made while coding

All three changes were made after reading passages and before any share price was looked at.

1. United States pipeline gas was excluded from the price question. The first draft counted all natural gas, which
   treated CF Industries' and Atmos Energy's domestic gas bills as if they moved with Gulf supply. This moves
   CF Industries from `mixed` to `helped` and leaves Atmos Energy with no points.
2. The rule for quotes that point both ways was made explicit. The first draft only said "both as material".
3. The note about derivatives tables was added after a blind second coder read ONEOK's table as a sensitivity of
   results. It confirms the original codes, so no score changed.

## Corrections from the pre-test review

A reviewer checked the coding against these rules before any share price was looked at. The rules did not change. Four
answers did, each because the filing did not support the original code:

| Company | Question | Was | Now | Reason | Signed score |
|---|---|---|---|---|---|
| Phillips 66 | footprint | 1 | 2 | Its filing gives a 30% share in the Ras Laffan plant in Qatar. Chevron already had 2 for the same plant | 0, unchanged |
| EOG | footprint | 1 | 2 | Its filing gives a 100% interest in a United Arab Emirates concession. An ownership share scores 2 | 0, unchanged |
| Mosaic | footprint | 1 | 2 | Its filing values its Saudi holding at about $1.5 billion. An asset figure scores 2 | 0, unchanged |
| Linde | price | 2 | 1 | The quote said energy is its largest cost. The next sentence says that is electricity, natural gas and diesel, so the part that moves with Gulf supply is one factor among several | -3 to -2 |

The review also looked at the change that moved CF Industries to `helped`. The rule is general and it was applied to every
company, but it was written after reading CF's filing. The returns test therefore includes a check with domestic gas
counted: CF Industries at 0 and Atmos Energy at -1.

Close calls left as coded: Matson's filing mentions freight rates, but both coders scored it on fuel only. C.H. Robinson
earns and pays ocean freight rates, and the second coder called it `both`.

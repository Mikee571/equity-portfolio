# Short hold-outs, reused data and real costs (December 2026)

In December I went back over my own backtests with a five-point list of what could be wrong with them. The first two points (data checks and survivorship) are in the [equity screener README](../../equity-screener) and the [synthesis](../../SYNTHESIS.md). This page covers the last three: short hold-outs and reused data, delisting returns and costs, and the fact that one person wrote all the code.

## What a 2–3 year hold-out can confirm

Three tests passed development and then opened their hold-out. I measured the noise from each test's own development sample (effect × √years / t) and assumed the true effect is half the development one, because a test that passes narrowly almost always overstates what is there.

| Test | Development | Hold-out | Power, half the effect | Power, full effect | Result |
|---|---|---|---|---|---|
| US post-earnings drift, D10 − D1 | 12 years, t 2.2 | 2.6 years | 13% | 27% | t 1.0 |
| US microcaps, drift D10 net | 8 years, t 2.37 | 2.75 years | 17% | 40% | t 1.15 |
| Japan, drift D10 − D1 | 13 years, t 1.7 | 7.8 years | 16% | 37% | t 1.69 |

Each hold-out had a 13–17% chance of passing even if the effect was real, so their failing says very little. The general rule is uncomfortable: if development barely passes (t around 2.2), the hold-out has to last about 2.2 times as long as development to have even odds of confirming half the effect. Twelve years of development would need 27 years of hold-out. Splitting 15 years into 12 and 3 doesn't give you a confirmation, just a second, much weaker test.

All three point the same way (t 1.0, 1.15, 1.69). That fits an effect that is real but smaller than in development, and it also fits nothing at all. I'm not re-reading these tests under a new criterion; their pre-registrations stand.

## Multiple testing across the whole project

The synthesis interval table has 50 contrasts. If nothing worked I'd expect 2.3 of them with |t| > 2 by chance, and there are 6. Three of those six are results against an idea (opening range breakouts, intraday momentum, buying puts in bubbles), which confirm that something doesn't work.

Correcting for all 50 at once (Holm, which controls the chance of any false positive, and Benjamini-Hochberg, which controls the share of false ones among those that pass), only one positive result survives: the most profitable third of stocks outside the US, long only, from the JKP factor data (t 3.9). Trend following with futures (t 2.66) passes its own bar, which was set low because the idea has decades of evidence outside my data, but it doesn't survive the project-wide correction. In other words it passes on the outside evidence, not on mine.

## What changes

Almost none of the data I already have is clean. The US panel of stocks above $1B from 2012 to 2026 has been looked at by the whole screener and about fourteen other tests. From now on:

- Before splitting a sample into development and hold-out, I compute the hold-out's power with half the effect I expect. Below 50% I don't make a date hold-out, because it would only use up data.
- Confirmation comes from somewhere else: a market I haven't touched (UK, Switzerland, the Nordics, Canada, Australia), with its own pre-registration, or data going forward from a fixed date.
- A new idea tested on the US 2012–26 panel counts as exploratory. It can suggest a hypothesis, not confirm one.
- The synthesis keeps the project-wide count, recomputed every time a test is added.

## Real costs

The backtest charges a flat 10 bp per side. I reran it on survivors from February 2016 to September 2026 (the spread estimates need Alpaca's daily bars, which start in 2016) with four cost models per side:

- the flat 10 bp;
- each stock's estimated half-spread on the trading day (Abdi-Ranaldo, from the previous 21 days);
- that spread plus 0.5% currency conversion per side, which is what a euro account at XTB pays on US shares;
- that spread plus $1 per order at IBKR, with a $4,000 or a $20,000 portfolio.

The top 10 turns over 27% a month, about 12 orders a month, and the average half-spread it trades at is 0.31% (median 0.11%). The screen often buys stocks less liquid than the average company in a universe above $1B.

Figures from the panel after the third data fix of 9 December (ExxonMobil and missing share counts, see the screener README); on the earlier panel the top 10 was +2.1% with flat costs and −1.6% for the euro account.

| Costs | Top 10 CAGR | Universe CAGR | Top 10 − universe | t |
|---|---|---|---|---|
| Flat 10 bp | 13.3% | 13.4% | +1.2% | 0.26 |
| Estimated spread | 11.6% | 12.9% | 0.0% | 0.01 |
| Spread + 0.5% FX (euro account) | 8.1% | 12.1% | −2.5% | −0.56 |
| IBKR, $4,000 | 7.6% | 12.9% | −3.7% | −0.83 |
| IBKR, $20,000 | 10.8% | 12.9% | −0.7% | −0.16 |

The universe column has the same cost model as the top 10, except in the IBKR rows, where it carries only the spread (a fixed fee on 1,000 orders a month makes no sense). The excess is the mean of the monthly differences, not the difference of the CAGRs.

Going from 10 bp to the estimated spread costs 1.5 points a year. Currency conversion costs 3.3 more, because every rotation pays 0.5% twice. On $4,000 the fixed commission alone is about $150 a year, 3.7% of the portfolio. For a small euro investor the top 10 would have trailed simply buying the universe, and that is before delistings, which already take 2.6 points off the gross result.

The Abdi-Ranaldo spread is a noisy estimate stock by stock, and for large caps it tends to come out above the quoted spread. About 4% of traded weight has no Alpaca bars and gets the median. Read it as an order of magnitude.

## A second calculation

I can't get a second person, but I can get a second calculation. I took only the list of top 10 stocks each month and recomputed the return with yfinance prices and plain pandas, without going through any of the backtest code (price loading, forward returns or weights). In the 153 months where yfinance has all ten stocks, the correlation with the backtest is 0.9998, the median difference is zero, and the CAGR is 14.92% in the backtest against 14.84%. One month differs by more than a point:

- December 2020 (+1.2 points for the portfolio), from Supernus: +18.1% in the backtest, +6% in yfinance. Here yfinance is wrong: for SUPN in those weeks it returns prices around $5 that don't belong to Supernus. Alpaca's ($21.30 to $25.16) are the right ones.

A first pass also showed October 2026 off by 4.6 points. That wasn't the backtest, which already stopped at the last complete month, but this script and the cost script, whose last month only ran to 7 October. `prices.month_end` now drops a final month the data doesn't cover to its end.

This checks the return engine, not the selection (reading XBRL, building the panel, scoring). That side I checked against Open Source Asset Pricing ([osap-check](../osap-check), correlation 0.88 on gross profitability) and with the data checks added in December. What none of this can catch is a design choice I can't see myself. Only another person reviewing it would fix that.

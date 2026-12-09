# Cash profitability filter

30 October 2026. Operating profitability was the only lead that showed up in three different places: the [OSAP scan](../osap-scan), the low leg in the [OSAP check](../osap-check) and my [Fama-French regressions](../factor-models). So I tried using it to exclude rather than to pick: drop the 20% of the universe with the lowest operating cash flow over assets. The rules are in [`PREREGISTRATION.md`](PREREGISTRATION.md), written before computing the signal. I chose cash profitability precisely because I had already looked at gross profitability.

## Development result (Feb 2012 to Dec 2023, 143 months, net of costs)

| | Excess over the universe | t | Tracking error |
|---|---|---|---|
| Universe without the bottom quintile | +0.44%/yr | 0.80 | 1.8% |
| The bottom quintile on its own | −1.96%/yr | −0.89 | 7.2% |
| Screener top 10 with the filter | +2.94%/yr | 0.82 | 12.2% |
| Screener top 10 without the filter | +2.85%/yr | 0.79 | 11.8% |

Neither development condition is met: I asked for t > 2 on the improvement and t < −2 on the bottom quintile. The direction is the expected one (the bottom quintile returns 9.9% a year against 13.0% for the universe), but the noise is bigger than the effect. Almost all of it comes from 2020–23. In 2012–16 and 2016–20 the difference is practically zero.

In the screener the filter changes nothing (+0.09% a year). The top 10 almost never includes companies from the bottom cash-profitability quintile, because ROE and the other factors already keep them out.

## What I do with it

I'm not using it. I don't open the 2024–26 hold-out either: since development fails there's nothing to confirm, and I'd rather keep those months unseen in case I ever test something else with this signal.

This fits the OSAP scan: the profitability family has t-stats of 2 to 2.7 in CRSP portfolios with hundreds of names, and in my universe of survivors above $1bn it stays at t 0.8. If the effect exists, it's too small for my data, and the screener already picks it up through ROE.

`python run_filter.py` reproduces development. `run_filter.py --holdout` is written but I haven't run it.

9 December 2026: the table is the re-run after fixing a market-cap bug in the screener panel (see [osap-check](../osap-check)). The original run gave +0.43%/yr (t 0.77) without the bottom quintile and −1.92% (t −0.86) for the quintile itself. The screener rows moved more (+3.6% to +2.9%) because the bug had also changed some of the top 10's picks. Still fails, and the hold-out is still closed. `monthly_dev.csv` is the new run.

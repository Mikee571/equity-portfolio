# Valuation models

| Folder / file | What it is |
|---|---|
| [`micron/`](micron) | Three-scenario DCF of Micron at the top of a memory cycle (Excel, built from SEC XBRL data) |
| [`jpm/`](jpm) | Residual income model of JPMorgan with three ROTE scenarios, the implied ROTE and peers (Excel, built from SEC data and the Q3 2026 release) |
| [`gtt/`](gtt) | Three-scenario DCF of GTT, driven by its order book and royalties per ship (Excel, built from company press releases) |
| [`adobe/`](adobe) | Four-scenario DCF of Adobe around AI disruption, with a reverse DCF of what the price implies (Excel, built from SEC XBRL data and the Q4 FY2026 release; revised 2026-12-09 after the FY2027 guide) |
| [`deckers/`](deckers) | Four-scenario DCF of Deckers with revenue built by brand (HOKA, UGG), and a reverse DCF of the brand growth the price implies (Excel, built from SEC XBRL data and the Q2 FY2027 release) |
| [`intuit/`](intuit) | Four-scenario DCF of Intuit by segment, without Mailchimp, with platform costs that don't shrink when TurboTax does, and a reverse DCF (Python only, built from SEC XBRL data and the Q1 FY2027 release) |
| `models.py` | The same models in Python, used by the dashboard and the Monte Carlo |
| `test_models.py` | Checks that `models.py` gives exactly the Excel values with the default inputs |
| `monte_carlo.py` | 20,000 simulated DCFs per company (Micron, GTT, JPM and Deckers; not Adobe yet) instead of three or four scenarios |

## Monte Carlo: from three scenarios to a distribution

Three scenarios hide two things: how likely each one is, and what happens in between. So I drew 20,000 sets of assumptions for each company and ran the same DCF on every one. Distributions are centred on my base case and documented in `monte_carlo.py`.

**Micron.**
- Revenue: FY27–28 growth is drawn around consensus.
- Cycle depth: how far revenue falls back by FY31 is lognormal around the base case, roughly −53% from FY28. The 5–95% range runs from a deep bust to no downturn at all.
- Normalised margin: centred on 35% and **correlated (0.6) with revenue**. In memory, prices drive both, so a mild downturn and decent margins tend to come together.
- Capex: follows revenue only partly, because fabs are committed years ahead.
- Discount rate: WACC ±1.5 pp. Terminal growth 2–4%.

**GTT.**
- Orders: the average LNG-carrier-equivalent orders a year for 2027–35 are lognormal around ~60, my LNG-carrier-equivalent reading of the company's 10-year estimate (c.550 LNG carriers plus ethane carriers, FSRUs, FLNGs and onshore tanks), with a 5–95% range of about 37–98. Each year then varies around that average, because orders are lumpy.
- Royalty per ship: €9.5mm ± €0.75mm.
- Other inputs: WACC ±1 pp, terminal growth 0–2.5%, and GTT Marine growth of 3–12%.

| | Price | Base-case DCF | 5th pct | Median | 95th pct | Runs above the price | Main driver (rank correlation) |
|---|---|---|---|---|---|---|---|
| Micron | $879 | $542 | $369 | $539 | $951 | **7.5%** | Depth of the downturn (+0.82), then normalised margin (+0.76) |
| GTT | €212 | €160 | €77 | €154 | €310 | **22%** | Average orders a year (+0.80), then WACC (−0.27) |
| JPM | $340 | $276 | $170 | $274 | $458 | **23.9%** | Long-run ROTE (+0.72), then cost of equity (−0.60) |
| Deckers | $82 | $123 | $80 | $124 | $204 | **94%** | HOKA growth (+0.78), then long-run margin (+0.68) |

![Micron Monte Carlo](figures/mc_micron.png)
![GTT Monte Carlo](figures/mc_gtt.png)
![JPM Monte Carlo](figures/mc_jpm.png)
![Deckers Monte Carlo](figures/mc_deckers.png)

For JPM the long-run ROTE is drawn around management's 17% target (±2.5 pp), with a 30% chance of a credit cycle that drops ROTE to 8–14% in years 2–3.

For Deckers (added in December 2026) one draw of brand health moves three things together: HOKA growth (±4 pp around the base path of 9/6/4%), half of UGG's (±4 pp around 3/2/2%) and the long-run operating margin (21% ± 3 pp, correlation 0.6). When a brand fades it loses growth and pricing power at the same time. The FY28 margin is 20–23%, WACC ±1 pp and terminal growth 2–4%.

### So what

- **The medians land on the base cases** ($539 vs $542, €154 vs €160, $124 vs $123 for Deckers). That's a check that the distributions are centred where I meant them to be, not a finding.
- "Expensive" survives the uncertainty for Micron: only about one simulated world in 13 is worth more than the October price of $879. After the November sell-off, at $595, it's 35% of runs, which is one reason the view is now full price (see the pitch). GTT and JPM are different. About one run in four beats the price (22% and 24%), which fits "a full price" rather than "expensive". For GTT that share was 8.7% while I had the beta set by hand at 0.9. It rose when I switched to the Blume-adjusted regression beta that the other models use.
- The answer depends on how wide you think the uncertainty is. With the key distributions 50% wider, the shares for Micron and GTT rise to 15% and 29%. Fatter tails put more weight on the good outcomes the market is paying for.
- This also exposed an inconsistency in my own work. In the scenario version I gave Micron's bull case a 20% probability. In the Monte Carlo, outcomes that good come up only ~5% of the time. One of the two is too generous, and I'd rather point that out than hide it. Either way, the stock comes out expensive.
- Deckers is the opposite case, and the result is weaker evidence than it looks. 94% of runs are worth more than the $82 I used in the pitch (96% at the 9 December close of $78.42, 86% with 1.5x wider distributions). But the distribution is centred on my base case, and the price sits on my Fade case, which only 6% of runs reach, while the scenario version puts 35% on Fade or worse. It's the same kind of inconsistency as Micron's bull case, the other way round. Adding a fade regime (in 35% of runs brand health is 1.5 standard deviations lower) still leaves 84% of runs above the price, with a median of $111. What the simulation can't tell me is whether the base case is right, and with a fashion brand that is the whole question: in 2016 the market paid 15 times earnings for UGG and it was right.
- The ranking of drivers matches the qualitative thesis. For Micron it's how deep the cycle turns, not the discount rate. For GTT it's how many ships get ordered. Nothing else comes close.

```
cd valuation
python -m unittest test_models -v   # Python models == Excel
python monte_carlo.py               # ~5 seconds; writes results/ and figures/
```

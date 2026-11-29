# Intuit: what the price says about AI, TurboTax and QuickBooks

November 2026. Intuit came out of a search for high-quality companies trading at a discount. It was the clearest one: down 66% from its July 2025 peak and at about 10.5x next year's expected earnings, with a 30% operating margin and revenue still growing 12%. It asks the same question as my Adobe model, how much AI disruption is already in the price, but with a twist: the part of Intuit most exposed to AI (TurboTax) is not the part that decides the value (QuickBooks).

My write-up is in the [pitch](../../equity-research/pitches/INTU_pitch.md). This folder holds the model.

## Files

- `fetch.py`: downloads the SEC company facts, prices, consensus and peers into `data/` (not committed). With `--filings` it also saves the 10-K, 10-Q and earnings releases as text.
- `history.py`: FY2016–26 from SEC XBRL: margins after SBC, FCF after SBC, buybacks, share count (`results/history_annual.csv`).
- `model.py`: the DCF by segment, four scenarios, reverse DCF and two sensitivity grids (`results/`).
- `topdown.py`: weekly sensitivity to the market, software and rates; drawdowns against software, Adobe and H&R Block; peer multiples.

Unlike the other five models, this one is Python only for now, with no Excel version.

```
cd valuation/intuit
python fetch.py
python history.py
python model.py
python topdown.py
```

## How the model works

It values Intuit without Mailchimp, which it agreed to sell to Bending Spoons in November for $3.68bn. I add $3.5bn for the sale (after an assumed tax on the gain the company expects) and take Mailchimp out of revenue and profit.

Revenue is built by segment: Global Business Solutions (QuickBooks, payroll, payments; 60% of revenue), TurboTax, Credit Karma and ProTax. FY2027 is the company's own November guidance midpoint in every scenario, $21.96bn without Mailchimp. Growth is set for FY28, FY31 and FY36 and interpolated in between.

The choice that matters most is how costs work. Intuit reports segment operating income before most of its costs. Its segments earn 73–77% on revenue, but R&D, customer success experts (including the people behind TurboTax Live), corporate sales and G&A, and SBC are kept at the platform level. In FY2026 those platform costs were 44% of revenue. So the model gives each segment a contribution margin (GBS 78%, TurboTax 82%, Credit Karma 55%, ProTax 75%; the split inside Consumer is mine, the company only gives 73% for the whole segment) and then deducts platform costs that grow at 2.5% a year plus half of revenue growth. If TurboTax shrinks, those costs don't shrink with it, and the margin falls. That is the mechanism the disruption case depends on.

Three more choices:

- SBC is a cost. Since August 2026 Intuit itself counts it in its adjusted numbers, which is why its adjusted EPS for FY2027 ($22.88–23.12) looks lower than FY2026's ($24.27 on the old definition) while growing 23–24% on the same basis.
- FY2026 free cash flow ($8.6bn) is not the run rate. It includes $1.3bn of deferred taxes against −$0.4bn and −$0.6bn the two years before. My reading is that it comes from the 2025 tax law that restored immediate R&D expensing, but I haven't checked the tax note. Without it, FCF after SBC is about $5.3bn, 24–25% of revenue.
- WACC 9.6%: 10-year UST at 4.91%, Blume-adjusted beta of 1.05 (monthly regression 2015–26: 1.07), 5% ERP, 9% debt at 5.25%. Same method as the other models.

## The four scenarios

| | Bull | Base | Erosion | Disruption |
|---|---|---|---|---|
| GBS growth FY28 / FY31 / FY36 | 14 / 12 / 7% | 12 / 9 / 5% | 9 / 6 / 3% | 6 / 3 / 1% |
| TurboTax growth, same years | 4 / 4 / 3% | 1 / 0 / 0% | −3 / −4 / −2% | −10 / −12 / −5% |
| Revenue CAGR FY27–36 | 8.7% | 6.2% | 3.5% | 0.3% |
| Operating margin FY31 / FY36 (after SBC) | 38.4 / 41.4% | 35.8 / 35.8% | 31.6 / 26.8% | 26.5 / 16.0% |
| Terminal growth | 3.5% | 3% | 1.5% | 0% |
| Value per share | $632 | $453 | $278 | $164 |
| Probability (mine) | 20% | 40% | 25% | 15% |

- Bull: QuickBooks keeps taking share with mid-sized companies and in payments and payroll, AI-assisted experts lift TurboTax, and Credit Karma grows again with credit.
- Base: GBS slows from 13.5% to 5% over ten years, TurboTax is flat (units −2% a year, price and assisted mix +2%). FY28 EPS is $24.1 without Mailchimp, about $25.9 with it, which is where consensus is.
- Erosion: AI makes tax returns and basic bookkeeping cheaper. TurboTax loses 3–4% a year and QuickBooks grows at half today's rate with less pricing.
- Disruption: AI agents do the return and the books for almost nothing. TurboTax falls 10–12% a year.

At $271.94 the weighted value is $402, 48% above the price. The probabilities are the same ones I used for Adobe.

## What the price implies

- Between my scenarios, the price sits almost exactly on erosion ($278).
- On the base case, the price needs 4.8 points less growth in every segment and every year: GBS growing 7% falling to 0% instead of 12% falling to 5%, TurboTax shrinking 4–5% a year, and Credit Karma almost flat.
- TurboTax alone can't explain it. If TurboTax disappeared from FY2028 and its platform costs stayed, the rest would still be worth $331.
- If no segment grew again from FY2028, Intuit would be worth $241 with platform costs frozen, or $194 if they kept rising 2.5% a year. So the price assumes a little growth, not none.
- The base case only equals the price at a 14.1% WACC.

The second sensitivity grid in `model.py` puts the two drivers side by side. TurboTax falling 10% a year costs about $57 a share in the base case. Platform costs growing two points faster a year costs about $70. Cost discipline after the May 2026 restructuring matters as much as TurboTax.

With rates: at a 4.5% 10-year UST the weighted value is $425; at 5.75%, $361.

## What I checked in the top-down

- For ten years Intuit moved with the market plus some software beta (weekly regression 2015–26: market 1.08, software 0.80, R² 0.53). Since 2025 the market loading has dropped to 0.33 (t 1.1) and software is 1.02: it trades as an AI and software story. Volatility went from 33% to 60% in 2026.
- It isn't a software sell-off or a tax-preparation sell-off. In 2026 Intuit is down 56%, the software ETF (IGV) 5%, and H&R Block is up 14%. If the market believed AI would make everyone's tax return free, H&R Block should be falling too.
- Intuit and Adobe have a weekly correlation of 0.70 in 2026. Owning both is close to one bet.

## Assumptions I'm least sure about

- Mailchimp's contribution (~$800mm a year, Q1 FY27 times four), the costs that leave with it and the tax on the gain.
- The contribution margins inside Consumer. If TurboTax earns less than 82%, the disruption case costs less.
- Platform cost growth. It is the single assumption that moves the margin most, and the company doesn't guide it.
- The FY2026 deferred tax explanation, which I haven't confirmed in the tax note.

## Sources

- SEC EDGAR: 10-K FY2026 (2026-09-09), 10-Q Q1 FY2027, earnings releases for Q4 FY2026 and Q1 FY2027 (8-K, exhibit 99.01), XBRL company facts.
- Yahoo Finance, 2026-11-27: prices, consensus, targets, peer multiples. FRED: 10-year UST.

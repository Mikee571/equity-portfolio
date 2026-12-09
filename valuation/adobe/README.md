# Adobe: what the price says about AI disruption

October 2026, revised on 9 December 2026 after the Q4 results and the FY2027 guide (the October version is in git history, commit 3cbd025). Adobe came out of a relative-value check of my screener. Against 45 software companies it has the 11th-percentile P/E and the 96th-percentile FCF yield, with ROIC in the top 7%. A business that good shouldn't trade at 15x earnings unless the market thinks the earnings are going away. So this model isn't really about forecasting Adobe. It asks how much AI disruption is already in the price.

My write-up is in the [pitch](../../equity-research/pitches/ADBE_pitch.md). This folder holds the model.

## Files

- `adobe_dcf.xlsx`: the model, all live formulas (1,256 of them). Blue cells are inputs, yellow ones are the key assumptions. Sheets:
  - Summary: the four scenarios side by side.
  - Inputs: market data, WACC, operating assumptions and the scenario paths, all with sources.
  - Historical: FY2019 to 9M FY2026 from SEC filings.
  - DCF: one block per scenario, plus two helper blocks.
  - Reverse DCF: the margin and perpetual growth the price implies, and two sensitivity grids.
  - Comps: mature software peers.
- `extract.py`: turns the SEC XBRL company facts into `data/adbe_annual_raw.csv` and `data/adbe_quarterly_raw.csv`.
- `build_model.py`: writes the workbook from those files plus the Q4 FY2026 press release and earnings script (FY26 actuals, year-end balance sheet, FY27 targets). Open the result in Excel to calculate it.
- `check_model.py`: after recalculating, checks every formula for errors and prints the key outputs.

## How the model works

It's a plain FCF model. The scenarios change only three things: revenue growth, operating margin and terminal growth. FY2026 is the actual ($26.64bn). FY2027 has a 53rd week worth about $520mm of revenue; I leave it out of the growth rates, which costs about $0.5 a share. Growth is set for FY27, FY31 and FY35 and interpolated in between. Margin is set for FY30 and FY35.

Two choices matter more than they look:

- I treat stock-based compensation as a cash cost. Adobe's non-GAAP operating margin is ~45%, but SBC is 8% of revenue (8.5% in the FY27 targets), and the company spends about $2bn a year on buybacks just to stop the share count growing. So the margin in the model is ~37% for FY26 and 36.5% for the FY27 targets. There is a switch in Inputs to add SBC back. That raises every value by 25–40%, which is why I didn't want it hidden.
- Working capital runs both ways. Adobe is paid upfront, so growth releases cash (deferred revenue). In the scenarios where revenue shrinks, that reverses and becomes a drag. The disruption case catches this automatically.

Before reading anything into the valuation I checked the near term. The base case FY27 revenue is $27.5bn, the company's target without the 53rd week. In October it was $29.0bn, in line with consensus then.

## The four scenarios

| | Bull | Base | Erosion | Disruption |
|---|---|---|---|---|
| FY27 growth (52 weeks) | 5% | 3.2% | 2% | 0% |
| Revenue CAGR FY26–35 | 5.9% | 3.5% | 0.3% | −3.8% |
| Margin FY35 (after SBC) | 40% | 36.5% | 30% | 22% |
| Terminal growth | 3% | 2.5% | 0% | −2% |
| Value per share | $371 | $280 | $174 | $104 |
| Probability (mine) | 15% | 40% | 30% | 15% |

- Bull: Adobe beats the FY27 guide and growth comes back. AI-first revenue and the shift towards CXO and Productivity lift growth to ~7% by FY31, and Creativity stabilises.
- Base: the FY27 guide (revenue +3.2% on 52 weeks, ARR +3%, Creativity flat, Productivity high single digits, CXO low double digits). The mix shift lifts growth to ~4%, then it fades. The margin stays at the guided 36.5%.
- Erosion: Creativity keeps shrinking as casual and SMB users move to cheaper AI tools, and the other two slow. Revenue is flat by FY31.
- Disruption: generative models replace the workflow. Revenue in FY35 is about 25% below FY27 and keeps shrinking.

At $208.10 (9 December close, before the results) the weighted value is $236, 13% above the price. In October, with the old scenarios and weights of 20/40/25/15, it was $311 at $263.82. I moved 5 points from bull to erosion after the guide; with the October weights the new value would be $246.

## What the price implies

The reverse DCF gives three ways to read $208.10:

- On the base revenue path, the price needs a flat margin of 27.0% from FY27, against 36.5% guided. That's the same 27.0% as in October: the price and the base case fell by about the same amount.
- As a perpetuity, it's FCF that doesn't grow at all (0.0% a year at my WACC). Adding SBC back, it's −2.4%. In October it was 2.3%.
- Between my scenarios, the price sits about a third of the way from erosion to base.

The discount rate matters a lot here. With the same method as Micron (Blume-adjusted beta of 1.26 on a raw 1.39, 5% ERP, 10-year at 4.94%) the WACC comes out at 10.8%. The WACC × growth grid on the Reverse DCF sheet shows how much the value moves with it.

## Assumptions I'm least sure about

- The scenario probabilities. They are the most subjective number in the model, and the weighted value is mostly a function of them.
- Organic growth. Adobe no longer gives an organic ARR figure, and from FY27 it will only update ARR once a year. The FY27 ARR target (+3%) is already organic, since Semrush closed in Q2 FY26.
- Leadership. The CFO left in June (Steve Day is interim), the head of the creative business left in September, and Anil Chakravarthy took over from Shantanu Narayen on 1 December. The FY27 guide is his first.
- Margin path. I keep the margin flat at 37% in the base case. If AI inference costs grow faster than pricing, gross margin will fall even if revenue holds.
- Timing. Cash flows from FY27 are discounted from the end of FY26 (27 November), at mid-year. Net cash is the year-end balance sheet.

Data: SEC 10-K FY2025, 10-Qs and 8-Ks for FY2026 (press releases of 12 March, 11 June, 10 September and 9 December 2026; CEO announcement of 3 September); Q4 FY2026 earnings script; Yahoo Finance as of 2026-12-09; TradingView peers as of 2026-10-25.

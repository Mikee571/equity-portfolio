# Stock Pitch: Adobe (Nasdaq: ADBE)

Date: 2026-10-25
Sector: Software: creative, document and marketing applications
Current Price: $263.82 (2026-10-23 close)
View: Full price (since 2026-12-09, at $208.10, after the FY2027 guide). In October, at $263.82, it was Cheap: the price already assumed a lot of erosion, and the business wasn't showing it yet.
Model: [`valuation/adobe/adobe_dcf.xlsx`](../../valuation/adobe)

---

## 0. Update after the Q4 FY2026 results (2026-12-09)

This was the test I wrote down in October, and Adobe failed it. The quarter was fine: revenue of $6.87bn and non-GAAP EPS of $6.38, both above the top of the guide, with a 44.4% non-GAAP margin. The rest wasn't.

- ARR ended FY26 at $28.10bn, up 9.5% against a 10.2% target. The company blames individual customer acquisition (less traffic at the top of the funnel, weaker conversion) and more scrutiny of enterprise expansions, and expects the first to carry into FY27.
- The FY27 revenue target is $27.90-28.10bn. FY27 has a 53rd week worth about $520mm, so on a normal year that is about $27.5bn, +3.2%. Ending ARR is guided to grow about 3%, Creativity to be flat, Productivity to grow high single digits and CXO low double digits. October consensus was $29.0bn.
- EPS goes the other way: $28.00-28.20 non-GAAP, above the $27.51 consensus, because the margin holds at 45% and the share count falls to about 365mm.
- AI-first ARR is no longer published. They now give AI-first revenue: over $450mm in FY26 and over $850mm targeted for FY27, still under 3% of revenue. There is no organic ARR figure without Semrush, and they say ARR will only be updated once a year from now on.

My position rules said to exit if FY27 guidance pointed to growth below 7% or organic ARR growth fell below 6%. Both have happened, so by my own October rules the thesis is broken.

I rebuilt the model on the new numbers: FY26 actuals, the year-end balance sheet, the 9 December close of $208.10 (before the results; $196.88 after hours) and new scenarios anchored on the FY27 guide. The 53rd week is left out of FY27 growth; it is worth about $0.5 a share.

| | Bull | Base | Erosion | Disruption |
|---|---|---|---|---|
| FY27 growth (52 weeks) | 5% | 3.2% | 2% | 0% |
| Revenue CAGR FY26–35 | 5.9% | 3.5% | 0.3% | −3.8% |
| Margin FY35 (after SBC) | 40% | 36.5% | 30% | 22% |
| Value per share | $371 | $280 | $174 | $104 |
| vs $208.10 | +78% | +35% | −16% | −50% |
| Probability | 15% | 40% | 30% | 15% |

The base case falls from $357 to $280, 22%. The price had already fallen 21% from $263.82 before the results, so the gap barely moved. With the probabilities shifted 5 points from bull to erosion the weighted value is $236, 13% above the close and 20% above the after-hours price. With the October weights it would be $246.

The reverse DCF says the same thing in another way. On the new base revenue path the price still needs a flat margin of 27.0% after SBC, exactly as in October, against 36.5% guided for FY27. As a perpetuity, the price now implies FCF that never grows (0.0% a year at a 10.8% WACC), down from 2.3% in October.

So the numbers still say the price assumes more damage than the guide shows. But the new base case only works if the margin holds at 36.5% and growth recovers from 3% to 4% through mix, and that is the same kind of bet that just failed on ARR. So I've changed the view from Cheap to Full price. The weighted value is still 13% above the close, but that gap rests on a base case I can no longer check against my own rules: the thesis broke on the measures I chose in October, and Adobe has stopped publishing the organic ARR and AI-first ARR I was going to watch. Calling it cheap again would need the base case to show up in the numbers first, a margin that holds at 36.5% and growth that picks up from 3%, not just a lower price. The sections below are the October pitch as written.

*Why I looked at it: Adobe came out of a relative-value check of my screener. Against 45 software companies it has the 11th-percentile P/E and the 96th-percentile FCF yield, with ROIC in the top 7%. It is down 25% in a year while the median software stock is flat.*

## 1. Thesis in one sentence

> At $264 the market is paying for Adobe to lose about a quarter of its margin, while revenue is still growing 12–13% and the margin is holding at 37% after SBC. AI disruption is a real risk, but the price already pays for a good part of it.

What the model says: at $264 the market is pricing Adobe somewhere between my base case ($357) and my erosion case ($200), a little closer to erosion. Equivalently, it is paying for FCF growth of 2.3% a year forever, or a margin that falls from 37% to 27% on consensus revenue.

## 2. Screening scorecard

| Metric | Value | Threshold | Pass? |
|---|---|---|---|
| P/E (trailing) | 14.7x | < 15x value / < 25x growth | Yes |
| ROE | 62% | > 15% | Yes, helped by buybacks shrinking equity |
| Debt/Equity | 0.57 ($6.4bn debt, $5.6bn cash) | < 1.0 | Yes, roughly net-debt neutral |
| Free cash flow | $10.6bn TTM ($8.5bn after SBC) | Positive & growing | Yes |
| PEG | ~1.2 on FY27 consensus EPS growth (12%) | < 1.5 | Yes |

## 3. The business

Adobe sells subscriptions to Creative Cloud (Photoshop, Illustrator, Premiere), Document Cloud (Acrobat) and enterprise marketing software. Since FY2026 it reports two customer groups: Creative & Marketing Professionals ($4.65bn of subscription revenue in Q3, +13%) and Business Professionals & Consumers ($1.91bn, +16%).

The numbers are still very good. FY2026 guidance is $26.6bn of revenue (+12%) and a ~45% non-GAAP operating margin. ARR was $27.5bn at the end of Q3. The company says AI-first ARR grew more than 150% a year and that it now has a billion monthly active users across its apps.

Two things make the reported numbers look better than the underlying business:

- Semrush. The acquisition closed in Q2 and brought ~$480mm of ARR. Without it, my rough estimate is that ARR is growing about 8%, not 10%.
- SBC. Stock-based compensation is 8% of revenue. Adobe spent $11.3bn on buybacks in FY2025, more than its free cash flow. That cut the share count from 490mm in FY2019 to 389mm, but about $2bn a year of it only offsets dilution.

## 4. Valuation

Four scenarios that differ only in growth, margin and terminal growth. Margins are after SBC.

| | Bull | Base | Erosion | Disruption |
|---|---|---|---|---|
| Revenue CAGR FY26–35 | 9.4% | 6.3% | 2.1% | −3.7% |
| Margin FY35 | 42% | 37% | 30% | 22% |
| Value per share | $510 | $357 | $200 | $110 |
| vs price | +93% | +35% | −24% | −58% |

With my probabilities (20/40/25/15) the weighted value is $311, 18% above the price.

The reverse DCF:

- Margin the price needs on the base revenue path: 27.0% from FY27, against 37% today.
- Perpetual FCF growth the price implies: 2.3% (0.2% if SBC is added back). In the relative-value check I said about −1%. That was wrong: I used FCF before SBC and a 9% discount rate.
- WACC at which the base case equals the price: 13.8%. My WACC is 11.0%.

Against mature software peers (Microsoft, Oracle, SAP, Salesforce, ADP, Intuit) Adobe trades at roughly a 30% P/E discount. The all-software median (36x) overstates it, because it includes Palantir and CrowdStrike.

## 5. Bull case

- The price already assumes a lot of damage. Even the erosion case, where growth goes to zero and margins drop 7 points, is worth $200, 24% below today.
- AI-first ARR is growing more than 150%, and freemium is adding users. If AI turns out to expand the market, the base case is worth $357 and the bull case $510.
- A lower discount rate. With net cash and A+ debt, an 11% WACC is conservative. At 9–10% the base case is $406–473.

## 6. Bear case

- The disruption case isn't far-fetched. If image, video and document work can be done by a model without the app, the subscription base shrinks, and working capital becomes a cash drain on the way down. That case is worth $110.
- Organic growth is slowing. Without Semrush, ARR growth is closer to 8%, and FY27 consensus is +9%.
- Leadership turnover in one year: the CFO resigned in June, the president of the creative business left in September, and a new CEO starts on 1 December.
- SBC and buybacks. Adobe has spent more than its FCF on buybacks. At a lower share price that is better value, but it leaves less cushion.

## 7. Catalysts to watch

| Catalyst | Expected timing | Impact if it happens |
|---|---|---|
| Q4 FY26 results and FY27 guidance (first under the new CEO) | mid-December 2026 | FY27 revenue guidance below ~$28.5bn would move me towards the erosion case |
| Organic ARR growth disclosed without Semrush | Q4 FY26 / Q1 FY27 | Below 8% supports erosion; above 10% supports base |
| AI-first ARR as a share of total | Each quarter | Rising from ~2% to over 10% would point to the bull case |
| Gross margin trend (AI compute costs) | Each quarter | A fall of more than 1–2 points a year breaks the flat-margin base case |

## 8. Position management rules

My call is cheap, not a sure thing. What I'm betting on is that the erosion the price assumes takes longer, or is smaller, than the market thinks. These rules check that bet against the numbers each quarter.

- Add if the price falls towards the erosion case (~$190–210) and the quarterly numbers still look like the base case: organic ARR growth of 8% or more, and a margin after SBC of 35% or more.
- Trim if the price reaches the base case (~$355). From there, the upside depends on the bull case.
- Exit if the thesis breaks, which means two quarters in a row of any of these: organic ARR growth below 6%, the margin after SBC below 33%, or FY27 guidance pointing to growth below 7%. At that point the business is the erosion case, and the price would no longer be cheap.
- Review after every quarterly release. The first real test is the Q4 FY26 results and FY27 guidance in mid-December, the first under the new CEO.

## 9. Sources

- Adobe 10-K FY2025 and 10-Qs for Q1–Q3 FY2026 (SEC XBRL company facts)
- Press releases (8-K): Q1 FY26 (2026-03-12), Q2 FY26 (2026-06-11), Q3 FY26 (2026-09-10); CEO appointment (2026-09-03); CFO resignation (2026-06-11)
- Yahoo Finance, 2026-10-23: price, beta, consensus, targets
- TradingView, 2026-10-25: peer multiples

---
*This document reflects personal research and is not investment advice.*

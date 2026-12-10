# Stock Pitch: Intuit (Nasdaq: INTU)

Date: 2026-11-29
Sector: Software: small-business accounting (QuickBooks), consumer tax (TurboTax), personal finance (Credit Karma)
Current Price: $271.94 (2026-11-27 close)
View: Cheap. The price sits on my erosion case, where AI takes 3–4% a year off TurboTax and QuickBooks grows at half today's rate.
Model: [`valuation/intuit/model.py`](../../valuation/intuit)

---

*Why I looked at it: I searched for high-quality companies trading at a discount, and Intuit was the clearest case. It is down 66% from its July 2025 peak and trades at about 10.5x next year's expected earnings, with a 30% operating margin and revenue still growing 12%. It also pairs with my Adobe pitch, which asks the same question: is AI going to sink subscription software?*

## 1. Thesis in one sentence

> At $272 the market is pricing Intuit as if AI will take away a good part of both of its franchises, tax returns first and small-business bookkeeping after. TurboTax is the exposed part and is worth less than the fall in the share price. To justify $272, QuickBooks also has to slow to half its current growth.

What the model says: between my scenarios the price is almost exactly the erosion case ($278 against a weighted $402). Even if TurboTax disappeared, the rest of the company would be worth $331. A version of Intuit that never grew again would be worth about $240.

## 2. Screening scorecard

| Metric | Value | Threshold | Pass? |
|---|---|---|---|
| P/E (trailing) | 15.5x | < 15x value / < 25x growth | Yes, as growth |
| ROE | 26% | > 15% | Yes, with $14bn of goodwill in equity |
| Debt/Equity | 0.36 ($6.9bn debt, $5.3bn cash and investments) | < 1.0 | Yes |
| Free cash flow | $8.6bn in FY2026, ~$5.3bn after SBC and without a one-off tax benefit | Positive & growing | Yes |
| PEG | ~0.9 on FY28 consensus EPS growth (13%) | < 1.5 | Yes |

## 3. The business

Since FY2027 (August 2026 to July 2027) Intuit reports three segments:

- Global Business Solutions, 60% of revenue: QuickBooks Online and Desktop, payroll, payments, small-business loans, Intuit Enterprise Suite and the accountant suite. $12.9bn in FY2026 (+16%). QuickBooks Online Accounting grew 23%. The company puts it down to "higher effective prices, mix shift, and customer growth", in that order.
- Consumer, 40%: TurboTax ($5.3bn, +7%), Credit Karma ($2.6bn, +20%) and ProTax ($0.6bn). TurboTax Live, where a human expert does or checks the return, grew 37% and is now 53% of TurboTax. Federal TurboTax units fell 2% to 39.0mm.
- Mailchimp ($1.26bn expected in FY2027, flat): being sold to Bending Spoons for $3.68bn, closing in early 2027. Intuit paid about $12bn for it in 2021.

What changed in the last year:

- TurboTax slowed. After the 2026 tax season it grew 7% and the company cut its outlook for the division. FY2027 guidance is +2–3%. In August the CEO said TurboTax's pricing, built to maximise revenue per customer, was driving some customers away. The FY2027 price changes will lower revenue per customer first.
- A restructuring in May 2026 to become "faster, leaner, and more focused": fewer people and fewer sites, costing $315mm.
- Credit Karma's FY2027 guidance was cut in November from +11–13% to +3–7% because of high rates and a shift in consumer behaviour.
- Since August 2026 Intuit counts SBC in its adjusted numbers. I always do, so this only makes its numbers comparable with mine.

## 4. Valuation

A DCF by segment without Mailchimp, with the sale proceeds added as cash. FY2027 is the company's guidance in every scenario. Each segment has its own contribution margin, and platform costs (R&D, experts, corporate costs and SBC, 44% of revenue in FY2026) grow at 2.5% a year plus half of revenue growth, so a shrinking TurboTax hurts the margin. WACC 9.6%.

| | Bull | Base | Erosion | Disruption |
|---|---|---|---|---|
| GBS growth FY28 → FY36 | 14% → 7% | 12% → 5% | 9% → 3% | 6% → 1% |
| TurboTax growth FY28 → FY36 | 4% → 3% | 1% → 0% | −3% → −2% | −10% → −5% |
| Operating margin FY31 (after SBC) | 38.4% | 35.8% | 31.6% | 26.5% |
| Value per share | $632 | $453 | $278 | $164 |
| vs price | +132% | +67% | +2% | −40% |

With my probabilities (20/40/25/15) the weighted value is $402, 48% above the price. These are the starting weights I use for every AI-disruption case. Adobe moved to 15/40/30/15 on 9 December, when the exit conditions in its pitch were met. I only make that move when conditions written in advance are met, and Intuit's (section 8) haven't been. With Adobe's weights it would be $384. The base case is close to consensus: $25.9 of FY28 EPS once Mailchimp is added back, against consensus at $25.9. The average analyst target ($357) sits between my erosion and base cases.

The reverse DCF:

- Growth the price needs: 4.8 points less than my base case in every segment and every year. That is GBS slowing from 7% to 0% instead of 12% to 5%, and TurboTax shrinking 4–5% a year.
- TurboTax on its own doesn't get there. With TurboTax gone and its costs kept, the rest is worth $331.
- With no growth at all from FY2028, Intuit is worth $241 with flat platform costs and $194 if they keep rising 2.5% a year.
- WACC at which the base case equals the price: 14.1%.

Against peers, Intuit trades at 11.8x FY27 adjusted EPS (with SBC) and 10.5x FY28. Adobe is at 8.6x forward, H&R Block 6.9x, Salesforce 12.4x, Workday 13.7x, Paychex 18.5x, ADP 23.6x and Microsoft 20.3x.

## 5. Bull case

- The part that decides the value is the safer one. QuickBooks sits at the centre of small-business finance in the US: accountants use it and recommend it, banks and payroll systems plug into it, and switching mid-year is costly. Online ecosystem revenue is still growing about 20%.
- The fall is Intuit-specific, not a sector call. In 2026 Intuit is down 56% while the software ETF is down 5% and H&R Block, the other big US tax preparer, is up 14%. If AI were about to make tax returns free, H&R Block should be falling too.
- Capital returns at a low price. Intuit bought back $5.4bn in FY2026 and $1.5bn in Q1 FY2027, has $6.4bn of authorisation left, and will add most of the $3.3bn of Mailchimp cash. Buying at 11x earnings is the best use of that cash.
- Margins are going up, not down. FY2027 guidance is +8–9% revenue and +17–18% adjusted operating income, after the restructuring.

## 6. Bear case

- AI reaches QuickBooks, not just TurboTax. If an agent can keep the books, a small business may not pay $50–200 a month for QuickBooks, and QuickBooks growth leans on price increases. That is the erosion case, which is the price.
- TurboTax is already losing units, and the new prices lower revenue per customer before any benefit shows up. The disruption case ($164) has TurboTax falling 10–12% a year.
- Capital allocation. Mailchimp was bought for about $12bn and is sold for $3.68bn five years later, more than $30 a share lost. Over FY2016–26 Intuit spent $19.3bn on buybacks and the diluted share count still rose from 265mm to 277mm.
- Governance and conduct. The CEO is also chairman. In 2022 Intuit agreed to pay $141mm to all 50 states over "free" TurboTax advertising, and in July 2026 an Ontario court certified a class action in Canada.
- Credit Karma depends on consumer credit and was just cut to +3–7% growth.

## 7. Catalysts to watch

| Catalyst | Expected timing | Impact if it happens |
|---|---|---|
| Mailchimp sale closes and the cash goes to buybacks | Early 2027 | Confirms the capital-return case; another acquisition instead would count against it |
| Q2 FY27 results | Late February 2027 (date not confirmed) | QuickBooks Online Accounting growth below 15% would move me towards erosion |
| 2027 tax season (reported with Q3 FY27) | May 2027 | TurboTax revenue below ~$5.2bn or units down more than 3% points to erosion or worse; units flat or up supports the base case |
| FY2028 guidance | August 2027 | GBS guided below 10% would be the first sign of the erosion path |
| Margin after SBC and platform cost growth | Each quarter | Platform costs growing faster than revenue undoes the restructuring |

## 8. Position management rules

My call is cheap, but the price is my erosion case, so the bet is that erosion is too pessimistic. These rules check that against the numbers.

- Add if the price falls towards the no-growth value (~$240) while the quarterly numbers still look like the base case: QuickBooks Online Accounting growing 15% or more and an operating margin after SBC of 33% or more.
- Trim if the price reaches the base case (~$450).
- Exit if the thesis breaks, which means any two of these: QuickBooks Online Accounting growth below 12% for two quarters, FY2027 TurboTax revenue below $5.2bn, or the margin after SBC below 32%. At that point the business is the erosion case and the price is no longer cheap.
- Review after every quarterly release. The real test is the 2027 tax season, reported in May.

## 9. Sources

- Intuit 10-K FY2026 and 10-Q Q1 FY2027 (SEC XBRL company facts and filings)
- Press releases (8-K): Q4 FY26 (2026-08-25), Q1 FY27 and the Mailchimp sale (2026-11-19); senior notes (2026-06-11)
- Yahoo Finance, 2026-11-27: price, beta, consensus, targets, peer multiples
- Press on TurboTax pricing and the 2026 tax season: Stocktwits, investing.com, Fortune, PYMNTS

---
*This document reflects personal research and is not investment advice.*

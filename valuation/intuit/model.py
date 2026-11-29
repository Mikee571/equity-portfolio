"""Intuit DCF by segment ($mm), without Mailchimp (sold to Bending Spoons for $3.68bn, closing in early 2027).
Fiscal years end on 31 July.

- Four lines of business: Global Business Solutions (QuickBooks, payroll, payments, Enterprise Suite), TurboTax,
  Credit Karma and ProTax. Each has its own contribution margin (revenue less the segment's direct costs; FY2026:
  GBS 77%, Consumer 73%). Platform costs come on top: R&D, customer success experts, corporate sales and G&A, and
  stock-based compensation, which I count as a cost. Platform costs grow at a + b x revenue growth, so if TurboTax
  shrinks they don't fall at the same pace.
- FY2027 is the November guidance midpoint without Mailchimp in every scenario. That gives an operating margin of 33.9%
  after SBC and before amortisation of acquired intangibles.
- Valued at 1 November 2026 (after Q1). Three quarters of FY2027 cash flow are left. Mid-year discounting within each
  fiscal year; FY2027-36 plus a terminal value.
- FCF = operating income after SBC x (1 - tax). Capex is close to depreciation ($221mm vs $187mm in FY2026) and working
  capital is negative and stable (customers pay upfront), so neither is modelled separately.
"""
from dataclasses import dataclass, replace
from pathlib import Path
import numpy as np, pandas as pd

OUT = Path(__file__).parent / "results"; OUT.mkdir(exist_ok=True)

PRICE = 271.94                   # close, 2026-11-27
SHARES = 266.0                   # 264.0mm outstanding on 12 Nov + ~2mm in-the-money options. Unvested RSUs (12.1mm) are
                                 # not added: their future cost is in the SBC I deduct as an expense.
CASH, DEBT = 5300.0, 6900.0      # 2026-10-31 (Q1 release): cash and investments; debt
MAILCHIMP_NET = 3500.0           # $3,310mm cash + $368mm of Bending Spoons stock, less tax on the gain the company expects
                                 # (not quantified): my assumption
NET_CASH = CASH - DEBT + MAILCHIMP_NET
YEARS = list(range(2027, 2037))
SEG = ["gbs", "turbotax", "ck", "protax"]
REV27 = dict(gbs=13113.0, turbotax=5415.0, ck=2773.5, protax=660.5)     # FY2027 guidance midpoints (CK cut in Q1)
CONTRIB = dict(gbs=0.78, turbotax=0.82, ck=0.55, protax=0.75)           # mine; weighted, it gives Consumer's 73% in FY2026
EBIT27 = 7450.0                  # non-GAAP guidance incl. SBC $8,104mm - ~$800mm Mailchimp contribution (Q1 x 4) + ~$150mm
                                 # of SBC and corporate costs that leave with it
CORP27 = sum(REV27[k] * CONTRIB[k] for k in SEG) - EBIT27               # FY2027 platform costs incl. SBC


@dataclass
class Inputs:
    tax: float = 0.22            # FY2026 24.1%; FY2023-25 17-20%
    rf: float = 0.0491           # 10-year UST, 2026-11-24
    raw_beta: float = 1.07       # monthly 2015-26 vs SPY (2021-26: 1.05; weekly 5y 1.18; Yahoo 0.92)
    erp: float = 0.05
    kd: float = 0.0525           # 2026 coupons: 4.95% and 5.50%
    corp_a: float = 0.025        # platform costs grow 2.5% a year...
    corp_b: float = 0.5          # ...plus half of revenue growth

    @property
    def wacc(self):
        coe = self.rf + (0.67 * self.raw_beta + 0.33) * self.erp     # Blume-adjusted beta, as in the other models
        mcap = PRICE * SHARES
        return (mcap * coe + DEBT * self.kd * (1 - self.tax)) / (mcap + DEBT)


@dataclass
class Scenario:
    name: str
    g: dict                      # by segment: growth in FY2028, FY2031 and FY2036 (interpolated in between)
    contrib_drift: float         # yearly change in GBS contribution margin (price, mix, AI)
    corp_a: float                # fixed growth of platform costs
    tg: float
    weight: float


SCENARIOS = [
    # Bull: QuickBooks keeps taking share in mid-market and payments/payroll, TurboTax Live and AI-assisted experts lift
    # price and units, Credit Karma grows again with credit; the restructuring leaves fixed costs low.
    Scenario("Bull", dict(gbs=(0.14, 0.12, 0.07), turbotax=(0.04, 0.04, 0.03), ck=(0.10, 0.08, 0.05), protax=(0.03, 0.03, 0.02)),
             0.000, 0.020, 0.035, 0.20),
    # Base: GBS slows from 13.5% in FY2027 to 5%; TurboTax flat (units -2% a year, price and assisted mix +2%); Credit
    # Karma with the credit cycle; platform costs +2.5% plus half of revenue growth.
    Scenario("Base", dict(gbs=(0.12, 0.09, 0.05), turbotax=(0.01, 0.00, 0.00), ck=(0.07, 0.06, 0.04), protax=(0.02, 0.02, 0.02)),
             0.000, 0.025, 0.030, 0.40),
    # Erosion: AI makes tax returns and basic bookkeeping cheaper; TurboTax loses units and price (-3 to -4% a year),
    # QuickBooks grows less and has to give up margin.
    Scenario("Erosion", dict(gbs=(0.09, 0.06, 0.03), turbotax=(-0.03, -0.04, -0.02), ck=(0.04, 0.03, 0.02), protax=(0.00, 0.00, 0.00)),
             -0.003, 0.030, 0.015, 0.25),
    # Disruption: AI agents do the return and the books for almost nothing; TurboTax falls 10-12% a year, QuickBooks is
    # left with low growth and less pricing, and Credit Karma stalls.
    Scenario("Disruption", dict(gbs=(0.06, 0.03, 0.01), turbotax=(-0.10, -0.12, -0.05), ck=(0.00, 0.00, 0.00), protax=(-0.03, -0.05, -0.03)),
             -0.008, 0.030, 0.000, 0.15),
]


def growth_path(a):
    """Growth FY2028-FY2036 from the FY2028, FY2031 and FY2036 anchors."""
    g28, g31, g36 = a
    return [g28 + (g31 - g28) * j / 3 for j in range(3)] + [g31 + (g36 - g31) * j / 5 for j in range(6)]


def project(s: Scenario, p: Inputs = Inputs()):
    paths = {k: growth_path(s.g[k]) for k in SEG}
    rev = dict(REV27); corp = CORP27; contrib = dict(CONTRIB); rows = []
    for i, y in enumerate(YEARS):
        if i:
            prev = sum(rev.values())
            for k in SEG:
                rev[k] *= 1 + paths[k][i - 1]
            contrib["gbs"] = CONTRIB["gbs"] + s.contrib_drift * i
            g = sum(rev.values()) / prev - 1
            corp *= 1 + s.corp_a + p.corp_b * g
        total = sum(rev.values())
        ebit = sum(rev[k] * contrib[k] for k in SEG) - corp
        rows.append(dict(year=y, revenue=total, **{f"rev_{k}": rev[k] for k in SEG}, corp=corp, ebit=ebit,
                         margin=ebit / total, fcf=ebit * (1 - p.tax)))
    return pd.DataFrame(rows)


def value(s: Scenario, p: Inputs = Inputs()):
    df = project(s, p)
    w = p.wacc
    t = np.array([0.375] + [k + 0.25 for k in range(1, len(df))])     # FY2027: 3/4 left, at its midpoint
    cf = df.fcf.values.copy(); cf[0] *= 0.75
    pv = (cf / (1 + w) ** t).sum()
    tv = df.fcf.iloc[-1] * (1 + s.tg) / (w - s.tg)
    pv_tv = tv / (1 + w) ** (t[-1] + 0.5)
    equity = pv + pv_tv + NET_CASH
    return equity / SHARES, dict(pv_fcf=pv, pv_tv=pv_tv, tv_share=pv_tv / (pv + pv_tv))


def solve(fun, lo, hi, target=PRICE):
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if fun(mid) < target else (lo, mid)
    return mid


if __name__ == "__main__":
    p = Inputs(); base = SCENARIOS[1]
    mc = PRICE * SHARES
    print(f"WACC {p.wacc:.2%}  price {PRICE}  shares {SHARES}  market cap {mc:,.0f}  net cash incl. Mailchimp {NET_CASH:,.0f}  "
          f"EV {mc - NET_CASH:,.0f}  EV / FY27 EBIT ex-Mailchimp {(mc - NET_CASH) / EBIT27:.1f}x  FY27 platform costs {CORP27:,.0f} "
          f"({CORP27 / sum(REV27.values()):.1%} of revenue)")
    res = []
    for s in SCENARIOS:
        v, d = value(s, p)
        df = project(s, p); df.round(1).to_csv(OUT / f"proj_{s.name.lower()}.csv", index=False)
        r = df.set_index("year")
        res.append(dict(scenario=s.name, weight=s.weight, value=v, vs_price=v / PRICE - 1,
                        rev_2031=r.loc[2031, "revenue"], tt_2031=r.loc[2031, "rev_turbotax"], gbs_2031=r.loc[2031, "rev_gbs"],
                        margin_2031=r.loc[2031, "margin"], margin_2036=r.loc[2036, "margin"],
                        cagr_27_36=(r.loc[2036, "revenue"] / r.loc[2027, "revenue"]) ** (1 / 9) - 1,
                        eps_2028=(r.loc[2028, "ebit"] * (1 - p.tax)) / SHARES, tv_share=d["tv_share"]))
    res = pd.DataFrame(res)
    wv = (res.value * res.weight).sum()
    pd.set_option("display.width", 200)
    print(res.round(3).T.to_string())
    print(f"\nProbability-weighted value (20/40/25/15) ${wv:.1f} ({wv / PRICE - 1:+.0%})")
    res.to_csv(OUT / "scenarios.csv", index=False)

    # --- reverse DCF
    def scaled(k):  # every Base growth rate shifted by k points (all segments, all years)
        return replace(base, g={s: tuple(x + k for x in base.g[s]) for s in SEG})
    ik = solve(lambda k: value(scaled(k), p)[0], -0.30, 0.20)
    iw = solve(lambda b: -value(base, replace(p, raw_beta=b))[0], 0.0, 5.0, target=-PRICE)
    tt0 = value(replace(base, g={**base.g, "turbotax": (-0.99, -0.99, -0.99)}), p)[0]
    z = replace(base, g={s: (0, 0, 0) for s in SEG}, tg=0.0)
    print(f"Reverse DCF: the price equals the Base with {ik * 100:+.1f} points of growth in every segment and year; "
          f"or a WACC of {replace(p, raw_beta=iw).wacc:.1%}")
    print(f"Base with TurboTax gone from FY2028 (and its platform costs kept): ${tt0:.0f}")
    print(f"No growth in any segment from FY2028, terminal 0%: ${value(replace(z, corp_a=0.0), p)[0]:.0f} with platform costs frozen; "
          f"${value(z, p)[0]:.0f} if they keep rising 2.5% a year")

    g1 = pd.DataFrame({f"{w:.1%}": {f"{k * 100:+.0f} pp": value(scaled(k), replace(p, raw_beta=((w - 0.088 * p.kd * (1 - p.tax)) / 0.912 - p.rf) / p.erp / 0.67 - 0.33 / 0.67))[0]
                                    for k in [-0.08, -0.05, -0.03, 0.0, 0.02]} for w in [0.08, 0.09, 0.0963, 0.105, 0.115]}).T
    print("\nValue per share (Base): WACC (rows) x points of growth vs Base (columns)\n", g1.round(0).to_string())
    g1.to_csv(OUT / "sensitivity_wacc_growth.csv")
    g2 = pd.DataFrame({f"{a:.1%}": {f"{x:+.0%}": value(replace(base, corp_a=a, g={**base.g, "turbotax": (x, x, x)}), p)[0]
                                    for x in [-0.10, -0.05, -0.02, 0.0, 0.03]} for a in [0.015, 0.025, 0.035, 0.045]}).T
    print("\nValue per share (Base): fixed growth of platform costs (rows) x TurboTax growth a year from FY2028 (columns)\n", g2.round(0).to_string())
    g2.to_csv(OUT / "sensitivity_corp_turbotax.csv")
    for rf in [0.045, 0.0491, 0.0575]:
        q = replace(p, rf=rf)
        print(f"10y UST {rf:.2%}: WACC {q.wacc:.1%}, weighted value ${sum(s.weight * value(s, q)[0] for s in SCENARIOS):.0f}")
    pd.DataFrame([dict(weighted=wv, wacc=p.wacc, implied_shift_pp=ik * 100, implied_wacc=replace(p, raw_beta=iw).wacc,
                       turbotax_zero=tt0, net_cash=NET_CASH, shares=SHARES)]).to_csv(OUT / "reverse_dcf.csv", index=False)

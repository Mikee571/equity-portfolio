"""Python versions of the Excel models (micron/, gtt/, jpm/, adobe/, deckers/), used by the dashboard and by monte_carlo.py.

The defaults are the same inputs as each folder's build_model.py.
test_models.py checks that these functions reproduce the Excel results.
"""
from dataclasses import dataclass, field, replace

# ------------------------------------------------------------------ Micron ($mm)


@dataclass
class MicronScenario:
    growth: list
    margin: list
    capex: list
    norm_margin: float


MICRON_SCENARIOS = {
    "Bear": MicronScenario([0.60, -0.45, -0.35, 0.05, 0.08], [0.72, 0.35, 0.10, 0.15, 0.20],
                           [45000, 30000, 20000, 20000, 21000], 0.20),
    "Base": MicronScenario([1.07, 0.16, -0.25, -0.30, -0.10], [0.80, 0.75, 0.55, 0.40, 0.35],
                           [50000, 60000, 50000, 45000, 42000], 0.35),
    "Bull": MicronScenario([1.15, 0.25, 0.05, -0.05, 0.03], [0.82, 0.80, 0.70, 0.60, 0.50],
                           [55000, 70000, 70000, 65000, 65000], 0.50),
}


@dataclass
class MicronInputs:
    price: float = 878.84
    shares: float = 1147
    cash: float = 73480
    debt: float = 2792 + 2387
    deposits: float = 12747
    deposits_as_debt: bool = True
    rf: float = 0.051
    raw_beta: float = 2.23
    erp: float = 0.05
    kd: float = 0.055
    tax: float = 0.15
    g: float = 0.03
    ronic: float = 0.15
    nwc: float = 0.10
    da_catch_up: float = 0.20
    rev0: float = 133188
    da0: float = 9503
    capex0: float = 27370
    wacc_override: float = None

    @property
    def wacc(self):
        if self.wacc_override is not None:
            return self.wacc_override
        coe = self.rf + (0.67 * self.raw_beta + 0.33) * self.erp
        mcap = self.price * self.shares
        return (mcap * coe + self.debt * self.kd * (1 - self.tax)) / (mcap + self.debt)


def micron_value(s: MicronScenario, p: MicronInputs = MicronInputs()):
    """Returns value per share and the yearly table (FY2027-31)."""
    w = p.wacc
    rev_prev, da_prev, capex_prev = p.rev0, p.da0, p.capex0
    rows, pv_sum = [], 0.0
    for t in range(5):
        rev = rev_prev * (1 + s.growth[t])
        ebit = rev * s.margin[t]
        da = da_prev + p.da_catch_up * (capex_prev - da_prev)
        fcf = ebit * (1 - p.tax) + da - s.capex[t] - p.nwc * (rev - rev_prev)
        pv_sum += fcf / (1 + w) ** (t + 0.5)             # mid-year convention
        rows.append(dict(year=2027 + t, revenue=rev, operating_margin=s.margin[t], fcf=fcf))
        rev_prev, da_prev, capex_prev = rev, da, s.capex[t]
    tv_fcf = rev_prev * (1 + p.g) * s.norm_margin * (1 - p.tax) * (1 - p.g / p.ronic)
    pv_tv = tv_fcf / (w - p.g) / (1 + w) ** 4.5
    equity = pv_sum + pv_tv + p.cash - p.debt - p.deposits * p.deposits_as_debt
    return equity / p.shares, rows, pv_tv / (pv_sum + pv_tv)


def micron_implied_margin(p: MicronInputs = MicronInputs()):
    """Operating margin from FY29 onwards that justifies the price (base revenue and capex path)."""
    base = MICRON_SCENARIOS["Base"]

    def value(m):
        s = replace(base, margin=base.margin[:2] + [m] * 3, norm_margin=m)
        return micron_value(s, p)[0]
    v0, v1 = value(0.0), value(1.0)
    return (p.price - v0) / (v1 - v0)


# ------------------------------------------------------------------ GTT (€mm)

GTT_BACKLOG = {2026: 644.7, 2027: 655.0, 2028: 603.0, 2029: 221.3, 2030: 73.8}
GTT_SCENARIOS = {"Bear": dict(h2=15, orders=35, marine=0.03, g=0.00),
                 "Base": dict(h2=30, orders=60, marine=0.08, g=0.015),
                 "Bull": dict(h2=40, orders=75, marine=0.12, g=0.02)}


@dataclass
class GttInputs:
    price: float = 211.60
    shares: float = 37.067
    net_cash: float = 384.7 - 90.0
    debt: float = 90.0
    rf: float = 0.0475
    beta: float = 0.67 * 0.42 + 0.33   # Blume-adjusted regression beta, same method as the other models
    erp: float = 0.055
    kd: float = 0.04
    tax: float = 0.16
    royalty: float = 9.5
    royalty_growth: float = 0.02
    profile: tuple = (0.20, 0.55, 0.25)
    core_costs: float = 193.0
    cost_growth: float = 0.03
    marine0: float = 70.0
    marine_margin: float = 0.18
    services0: float = 22.0
    services_growth: float = 0.02
    da: float = 30.0
    capex: float = 30.0
    nwc: float = 0.10
    h2_share: float = 0.50
    wacc_override: float = None

    @property
    def wacc(self):
        if self.wacc_override is not None:
            return self.wacc_override
        coe = self.rf + self.beta * self.erp
        mcap = self.price * self.shares
        return (mcap * coe + self.debt * self.kd * (1 - self.tax)) / (mcap + self.debt)


def gtt_value(h2: float, orders, marine: float, g: float, p: GttInputs = GttInputs()):
    """Returns value per share and the yearly table (2026-2035).

    `orders` is either one number (the same every year 2027-35) or a list of nine yearly values."""
    w = p.wacc
    years = list(range(2026, 2036))
    per_year = list(orders) if hasattr(orders, "__len__") else [orders] * 9
    units = [h2] + per_year
    order_value = [units[k] * p.royalty * (1 + p.royalty_growth) ** (y - 2026) for k, y in enumerate(years)]
    rows, prev_rev, marine_rev = [], None, p.marine0
    for k, y in enumerate(years):
        new = sum(order_value[k - d] * p.profile[d - 1] for d in (1, 2, 3) if k - d >= 0)
        if k:
            marine_rev *= 1 + marine
        services = p.services0 * (1 + p.services_growth) ** (y - 2026)
        rev = GTT_BACKLOG.get(y, 0.0) + new + marine_rev + services
        ebitda = rev - p.core_costs * (1 + p.cost_growth) ** (y - 2026) - marine_rev * (1 - p.marine_margin)
        nopat = (ebitda - p.da) * (1 - p.tax)
        fcf = nopat + p.da - p.capex - (p.nwc * (rev - prev_rev) if k else 0.0)
        rows.append(dict(year=y, revenue=rev, ebitda_margin=ebitda / rev, fcf=fcf))
        prev_rev = rev
    pv = sum(r["fcf"] / (1 + w) ** (k - 0.5) for k, r in enumerate(rows) if k)   # mid-year convention
    pv_tv = rows[-1]["fcf"] * (1 + g) / (w - g) / (1 + w) ** 8.5
    equity = pv + pv_tv + p.net_cash + rows[0]["fcf"] * p.h2_share
    return equity / p.shares, rows, pv_tv / (pv + pv_tv)


def gtt_implied_orders(p: GttInputs = GttInputs()):
    """Orders a year 2027-35 that justify the price, everything else as in the base case."""
    b = GTT_SCENARIOS["Base"]
    v0 = gtt_value(b["h2"], 0, b["marine"], b["g"], p)[0]
    v1 = gtt_value(b["h2"], 1, b["marine"], b["g"], p)[0]
    return (p.price - v0) / (v1 - v0)


# ------------------------------------------------------------------ JPMorgan (residual income, $mm)

JPM_SCENARIOS = {
    "Bear": dict(rote=[0.19, 0.12, 0.11, 0.14, 0.15, 0.15, 0.15, 0.15, 0.15, 0.15], lr=0.15, payout=0.45),
    "Base": dict(rote=[0.20, 0.19, 0.18, 0.175, 0.17, 0.17, 0.17, 0.17, 0.17, 0.17], lr=0.17, payout=0.60),
    "Bull": dict(rote=[0.21, 0.21, 0.21, 0.21, 0.21, 0.205, 0.20, 0.20, 0.20, 0.20], lr=0.20, payout=0.65),
}


@dataclass
class JpmInputs:
    price: float = 339.72
    total_equity: float = 372000
    preferred: float = 21200
    bvps: float = 132.30
    tbvps: float = 112.64
    rf: float = 0.051
    beta: float = 1.015
    erp: float = 0.05
    g: float = 0.04
    coe_override: float = None

    @property
    def shares(self):
        return (self.total_equity - self.preferred) / self.bvps

    @property
    def tce(self):
        return self.tbvps * self.shares

    @property
    def coe(self):
        if self.coe_override is not None:
            return self.coe_override
        return self.rf + (0.67 * self.beta + 0.33) * self.erp


def jpm_value(rote, lr, payout, p: JpmInputs = JpmInputs()):
    """Residual income: value = TCE + PV(net income - r x opening TCE) + PV(terminal). Returns value per share."""
    r, tce, pv = p.coe, p.tce, 0.0
    tce0 = tce
    for t, x in enumerate(rote, start=1):
        ni = x * tce
        pv += (ni - r * tce) / (1 + r) ** t
        tce += ni * (1 - payout)
    pv_tv = (lr - r) * tce / (r - p.g) / (1 + r) ** len(rote)
    return (tce0 + pv + pv_tv) / p.shares


def jpm_implied_rote(p: JpmInputs = JpmInputs()):
    """ROTE that justifies today's P/TBV forever: P/TBV = (ROTE - g) / (r - g)."""
    return p.price / p.tbvps * (p.coe - p.g) + p.g


# ------------------------------------------------------------------ Adobe ($mm)

ADOBE_SCENARIOS = {  # growth FY27/FY31/FY35, margin FY30/FY35 (after SBC), terminal growth. Revised 2026-12-09 (FY27 guide)
    "Bull": dict(g=(0.05, 0.07, 0.05), m=(0.39, 0.40), tg=0.03),
    "Base": dict(g=(0.032, 0.04, 0.03), m=(0.365, 0.365), tg=0.025),
    "Erosion": dict(g=(0.02, 0.0, -0.01), m=(0.33, 0.30), tg=0.00),
    "Disruption": dict(g=(0.0, -0.06, -0.04), m=(0.27, 0.22), tg=-0.02),
}
ADOBE_PROBS = {"Bull": 0.15, "Base": 0.40, "Erosion": 0.30, "Disruption": 0.15}


@dataclass
class AdobeInputs:
    price: float = 208.10
    shares: float = 388.0
    cash: float = 5947
    debt: float = 6092
    rf: float = 0.0494
    raw_beta: float = 1.394
    erp: float = 0.05
    kd: float = 0.055
    tax: float = 0.21
    rev0: float = 26642
    rev_prev: float = 23769
    margin0: float = 0.371
    sbc: float = 0.0795
    sbc_is_cash: bool = True
    da: float = 0.01
    capex: float = 0.01
    nwc: float = 0.15
    q4_share: float = 0.0
    wacc_override: float = None

    @property
    def wacc(self):
        if self.wacc_override is not None:
            return self.wacc_override
        coe = self.rf + (0.67 * self.raw_beta + 0.33) * self.erp
        mcap = self.price * self.shares
        return (mcap * coe + self.debt * self.kd * (1 - self.tax)) / (mcap + self.debt)


def adobe_paths(g, m, p: AdobeInputs = AdobeInputs()):
    """Growth FY2027-35 and margin FY2026-35, interpolated linearly between the scenario anchors."""
    growth = [g[0] + (g[1] - g[0]) * j / 4 for j in range(4)] + [g[1] + (g[2] - g[1]) * j / 4 for j in range(5)]
    margin = [p.margin0 + (m[0] - p.margin0) * j / 4 for j in range(4)] + [m[0] + (m[1] - m[0]) * j / 5 for j in range(6)]
    return growth, margin


def adobe_value(g, m, tg, p: AdobeInputs = AdobeInputs(), margin_path=None):
    """Value per share. margin_path (10 values, FY2026-35) overrides the interpolated margins."""
    w = p.wacc
    growth, margin = adobe_paths(g, m, p)
    if margin_path is not None:
        margin = margin_path
    rev, prev, pv, fcf0, fcf = p.rev0, p.rev_prev, 0.0, None, None
    for t in range(10):
        if t:
            rev = prev * (1 + growth[t - 1])
        fcf = rev * (margin[t] * (1 - p.tax) + (not p.sbc_is_cash) * p.sbc + p.da - p.capex) + p.nwc * (rev - prev)
        if t:
            pv += fcf / (1 + w) ** (t - 0.5)             # mid-year convention
        else:
            fcf0 = fcf
        prev = rev
    pv_tv = fcf * (1 + tg) / (w - tg) / (1 + w) ** 8.5
    return (pv + pv_tv + p.cash - p.debt + p.q4_share * fcf0) / p.shares


def adobe_implied_margin(p: AdobeInputs = AdobeInputs()):
    """Flat margin from FY2027 that justifies the price, on the base revenue path."""
    b = ADOBE_SCENARIOS["Base"]
    v0, v1 = (adobe_value(b["g"], b["m"], b["tg"], p, [p.margin0] + [x] * 9) for x in (0.0, 1.0))
    return (p.price - v0) / (v1 - v0)


# ------------------------------------------------------------------ Deckers ($mm, fiscal years end 31 March)

DECKERS_SCENARIOS = {  # HOKA and UGG growth at FY28/FY32/FY36, operating margin at FY28/FY31/FY36, terminal growth
    "Bull": dict(h=(0.13, 0.10, 0.05), u=(0.05, 0.03, 0.02), m=(0.225, 0.24, 0.24), tg=0.035),
    "Base": dict(h=(0.09, 0.06, 0.04), u=(0.03, 0.02, 0.02), m=(0.215, 0.215, 0.21), tg=0.03),
    "Fade": dict(h=(0.05, 0.03, 0.02), u=(-0.03, -0.02, 0.0), m=(0.20, 0.18, 0.17), tg=0.02),
    "Bust": dict(h=(0.0, -0.02, 0.01), u=(-0.10, -0.04, 0.0), m=(0.18, 0.14, 0.13), tg=0.01),
}
DECKERS_PROBS = {"Bull": 0.20, "Base": 0.45, "Fade": 0.25, "Bust": 0.10}


@dataclass
class DeckersInputs:
    price: float = 81.99
    shares: float = 133.5
    net_cash: float = 1209.7
    rf: float = 0.0493
    raw_beta: float = 1.106
    erp: float = 0.05
    tax: float = 0.23
    rev27: float = 5712.5
    margin27: float = 0.23
    da: float = 0.014
    capex: float = 0.016
    nwc: float = 0.08
    h1_fcf: float = -46.4
    rev26: float = 5472.3
    hoka26: float = 2587.3
    ugg26: float = 2738.8
    hoka27_g: float = 0.08
    ugg27_g: float = 0.03
    other_g: float = 0.0
    months: float = 5
    wacc_override: float = None

    @property
    def wacc(self):  # no debt, so WACC = cost of equity
        if self.wacc_override is not None:
            return self.wacc_override
        return self.rf + (0.67 * self.raw_beta + 0.33) * self.erp


def deckers_paths(h, u, m):
    """Yearly HOKA growth, UGG growth (FY2028-36) and operating margin (FY2028-36), interpolated between the anchors."""
    def grow(a):
        return [a[0] + (a[1] - a[0]) * j / 4 for j in range(4)] + [a[1] + (a[2] - a[1]) * j / 4 for j in range(5)]
    margin = [m[0] + (m[1] - m[0]) * j / 3 for j in range(3)] + [m[1] + (m[2] - m[1]) * j / 5 for j in range(6)]
    return grow(h), grow(u), margin


def deckers_value(h, u, m, tg, p: DeckersInputs = DeckersInputs(), margin_path=None):
    """Returns value per share and the yearly table (FY2027-36). margin_path (9 values, FY2028-36) overrides the margins."""
    w = p.wacc
    gh, gu, margin = deckers_paths(h, u, m)
    if margin_path is not None:
        margin = margin_path
    hoka, ugg = p.hoka26 * (1 + p.hoka27_g), p.ugg26 * (1 + p.ugg27_g)
    other = p.rev27 - hoka - ugg                       # balancing item that reconciles to guided revenue
    rows, prev, pv = [], p.rev26, 0.0
    for t in range(10):
        if t:
            hoka *= 1 + gh[t - 1]
            ugg *= 1 + gu[t - 1]
            other *= 1 + p.other_g
        rev = hoka + ugg + other
        mg = p.margin27 if t == 0 else margin[t - 1]
        fcf = rev * (mg * (1 - p.tax) + p.da - p.capex) - p.nwc * (rev - prev)
        if t:
            pv += fcf / (1 + w) ** (t - 0.5)             # mid-year convention, from 31 Mar 2027
        rows.append(dict(year=2027 + t, revenue=rev, hoka=hoka, ugg=ugg, operating_margin=mg, fcf=fcf))
        prev = rev
    pv_tv = fcf * (1 + tg) / (w - tg) / (1 + w) ** 8.5
    h2 = rows[0]["fcf"] - p.h1_fcf                     # arrives on average halfway between today and 31 Mar 2027
    equity = (pv + pv_tv) / (1 + w) ** (p.months / 12) + h2 / (1 + w) ** (p.months / 24) + p.net_cash
    return equity / p.shares, rows, pv_tv / (pv + pv_tv)


def deckers_implied_margin(p: DeckersInputs = DeckersInputs()):
    """Flat operating margin from FY2028 that justifies the price, on the base revenue path."""
    b = DECKERS_SCENARIOS["Base"]
    v0, v1 = (deckers_value(b["h"], b["u"], b["m"], b["tg"], p, [x] * 9)[0] for x in (0.0, 1.0))
    return (p.price - v0) / (v1 - v0)

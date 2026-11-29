"""Top-down checks for Intuit: weekly sensitivity to the market, software and rates; drawdowns against software, Adobe
and H&R Block; peer multiples. Needs data/prices.csv and data/peers.csv from fetch.py.
"""
import warnings; warnings.filterwarnings("ignore")
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm

H = Path(__file__).parent
D, OUT = H / "data", H / "results"
p = pd.read_csv(D / "prices.csv", index_col=0, parse_dates=True).ffill()

w = p.resample("W-FRI").last()
r = np.log(w[["INTU", "SPY", "IGV", "ADBE", "HRB"]]).diff()
r["software_rel"] = r.IGV - r.SPY
r["ust10_pp"] = w["^TNX"].diff()
r = r.dropna(subset=["INTU", "SPY", "IGV", "ust10_pp"])
X = ["SPY", "software_rel", "ust10_pp"]
out = {}
for name, d in {"2015-2026": r.loc["2015":], "2021-2026": r.loc["2021":], "2025-2026": r.loc["2025":]}.items():
    m = sm.OLS(d.INTU, sm.add_constant(d[X])).fit(cov_type="HAC", cov_kwds={"maxlags": 4})
    out[name] = pd.DataFrame({"coef": m.params, "t": m.tvalues}); out[name].loc["R2"] = [m.rsquared, np.nan]
    print(f"WEEKLY {name} (n={len(d)})\n", out[name].round(3).to_string())
pd.concat(out).round(3).to_csv(OUT / "sensitivities.csv")
print(f"\nAnnual volatility INTU {r.INTU.loc['2015':].std() * np.sqrt(52):.0%} (2026: {r.INTU.loc['2026':].std() * np.sqrt(52):.0%}); SPY {r.SPY.loc['2015':].std() * np.sqrt(52):.0%}")
print(f"Weekly correlation INTU-ADBE 2021-26: {r[['INTU', 'ADBE']].loc['2021':].corr().iloc[0, 1]:.2f}; 2026: {r[['INTU', 'ADBE']].loc['2026':].corr().iloc[0, 1]:.2f}")

m = np.log(p[["INTU", "SPY"]].resample("ME").last()).diff().dropna().loc["2015":]
beta = np.cov(m.INTU, m.SPY)[0, 1] / m.SPY.var()
print(f"Monthly beta 2015-26 {beta:.2f}, Blume-adjusted {0.67 * beta + 0.33:.2f}")

for a, b, n in [("2020-02-19", "2020-03-23", "covid"), ("2021-11-19", "2022-10-14", "Nov-2021 to Oct-2022"),
                ("2025-07-30", str(p.index[-1].date()), "since the July 2025 peak"), ("2026-01-02", str(p.index[-1].date()), "in 2026")]:
    s = p.loc[a:b]
    print(f"{n}: INTU {s.INTU.iloc[-1] / s.INTU.iloc[0] - 1:+.0%}, ADBE {s.ADBE.iloc[-1] / s.ADBE.iloc[0] - 1:+.0%}, "
          f"IGV {s.IGV.iloc[-1] / s.IGV.iloc[0] - 1:+.0%}, HRB {s.HRB.iloc[-1] / s.HRB.iloc[0] - 1:+.0%}, SPY {s.SPY.iloc[-1] / s.SPY.iloc[0] - 1:+.0%}")

peers = pd.read_csv(D / "peers.csv").dropna(subset=["price"])
print("\n", peers[["ticker", "name", "pe_ttm", "pe_fwd", "rev_growth", "op_margin", "dd52"]].round(3).to_string(index=False))
peers.round(4).to_csv(OUT / "peers_20261127.csv", index=False)

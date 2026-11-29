"""Intuit FY2016-FY2026 (fiscal year to 31 July) from SEC XBRL company facts: margin after SBC, FCF after SBC, ROIC
with goodwill, buybacks net of SBC. $mm. Writes results/history_annual.csv.
"""
import json, warnings
from pathlib import Path
import pandas as pd
warnings.filterwarnings("ignore")
H = Path(__file__).parent
D, OUT = H / "data", H / "results"
f = json.load(open(D / "companyfacts.json"))["facts"]["us-gaap"]


def annual(tags, instant=False):
    res = {}
    for t in tags[::-1]:
        for u in f.get(t, {}).get("units", {}).values():
            for x in u:
                if x["form"] != "10-K" or pd.Timestamp(x["end"]).month != 7:
                    continue
                if not instant and ("start" not in x or not 350 <= (pd.Timestamp(x["end"]) - pd.Timestamp(x["start"])).days <= 380):
                    continue
                res[pd.Timestamp(x["end"]).year] = x["val"]
    return pd.Series(res, dtype=float).sort_index()


M = 1e6
A = pd.DataFrame({
    "revenue": annual(["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"]) / M,
    "op_income": annual(["OperatingIncomeLoss"]) / M,
    "net_income": annual(["NetIncomeLoss"]) / M,
    "pretax": annual(["IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
                      "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments"]) / M,
    "tax": annual(["IncomeTaxExpenseBenefit"]) / M,
    "sbc": annual(["ShareBasedCompensation", "AllocatedShareBasedCompensationExpense"]) / M,
    "cfo": annual(["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"]) / M,
    "capex_ppe": annual(["PaymentsToAcquirePropertyPlantAndEquipment"]) / M,
    "capex_sw": annual(["PaymentsToDevelopSoftware", "PaymentsForSoftware", "PaymentsToAcquireIntangibleAssets"]) / M,
    "amort_acq": annual(["AmortizationOfIntangibleAssets"]) / M,
    "buybacks": annual(["PaymentsForRepurchaseOfCommonStock"]) / M,
    "dividends": annual(["PaymentsOfDividendsCommonStock", "PaymentsOfDividends"]) / M,
    "acquisitions": annual(["PaymentsToAcquireBusinessesNetOfCashAcquired"]) / M,
    "shares_dil": annual(["WeightedAverageNumberOfDilutedSharesOutstanding"]) / M,
    "debt": (annual(["LongTermDebtNoncurrent", "LongTermDebt"], True).fillna(0) + annual(["LongTermDebtCurrent", "ShortTermBorrowings"], True).reindex(annual(["LongTermDebtNoncurrent", "LongTermDebt"], True).index).fillna(0)) / M,
    "cash": annual(["CashAndCashEquivalentsAtCarryingValue"], True) / M,
    "goodwill": annual(["Goodwill"], True) / M,
    "intangibles": annual(["IntangibleAssetsNetExcludingGoodwill", "FiniteLivedIntangibleAssetsNet"], True) / M,
    "equity": annual(["StockholdersEquity"], True) / M,
}).loc[2016:2026]
A["capex"] = A.capex_ppe.fillna(0) + A.capex_sw.fillna(0)
A["growth"] = A.revenue.pct_change()
A["op_margin"] = A.op_income / A.revenue
A["op_margin_ex_amort"] = (A.op_income + A.amort_acq.fillna(0)) / A.revenue     # after SBC, before acquisition amortisation
A["sbc_sales"] = A.sbc / A.revenue
A["tax_rate"] = A.tax / A.pretax
A["fcf"] = A.cfo - A.capex
A["fcf_after_sbc"] = A.fcf - A.sbc
A["fcf_sbc_margin"] = A.fcf_after_sbc / A.revenue
A["buyback_net_sbc"] = A.buybacks - A.sbc
nopat = (A.op_income + A.amort_acq.fillna(0)) * (1 - A.tax_rate.clip(0, 0.3))
A["roic_with_goodwill"] = nopat / (A.equity + A.debt - A.cash)     # cash only; investments are not netted (rough)
pd.set_option("display.width", 220)
print(A.round(3).T.to_string())
A.round(4).to_csv(OUT / "history_annual.csv")
print("\nRevenue CAGR FY2016-26:", f"{(A.revenue[2026] / A.revenue[2016]) ** 0.1 - 1:.1%}",
      " diluted shares:", f"{(A.shares_dil[2026] / A.shares_dil[2016]) ** 0.1 - 1:+.1%}/yr")
print("FY2016-26 totals: buybacks", f"{A.buybacks.sum():,.0f}", " SBC", f"{A.sbc.sum():,.0f}", " acquisitions (cash)",
      f"{A.acquisitions.sum():,.0f}", " dividends", f"{A.dividends.sum():,.0f}", " FCF", f"{A.fcf.sum():,.0f}")

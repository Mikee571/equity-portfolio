"""Downloads the data for the Intuit model: SEC company facts (and, optionally, the filings as text), prices,
consensus and peers from Yahoo Finance. Everything goes to data/, which is not committed (market data is not
redistributed); run this first.

    python fetch.py            # company facts, prices, consensus, peers
    python fetch.py --filings  # also the 10-K, 10-Q and earnings releases as text in data/reports/
"""
import json, re, sys, time, warnings
from pathlib import Path
import pandas as pd, requests, yfinance as yf
from bs4 import BeautifulSoup

warnings.filterwarnings("ignore")
D = Path(__file__).parent / "data"; D.mkdir(exist_ok=True)
UA = {"User-Agent": "Personal research script (contact: research@example.org)"}   # SEC asks for a descriptive agent
CIK = "0000896878"
FILINGS = {"10k_fy26": ("0000896878-26-000037", "intu-20260731.htm"),
           "10q_q1fy27": ("0000896878-26-000045", "intu-20261031.htm"),
           "8k_q1fy27": ("0000896878-26-000043", "fy27q1earningspressrelease.htm"),
           "8k_q4fy26": ("0000896878-26-000029", "fy26q4earningspressrelease.htm")}


def get(url):
    r = requests.get(url, headers=UA, timeout=60); r.raise_for_status(); time.sleep(0.3); return r


def to_text(html):
    s = BeautifulSoup(html, "html.parser")
    for t in s(["script", "style"]):
        t.decompose()
    for tr in s.find_all("tr"):
        cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]
        tr.replace_with(" | ".join(c for c in cells if c) + "\n")
    return re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t\xa0]+", " ", s.get_text("\n")))


if __name__ == "__main__":
    json.dump(get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{CIK}.json").json(), open(D / "companyfacts.json", "w"))
    if "--filings" in sys.argv:
        R = D / "reports"; R.mkdir(exist_ok=True)
        for k, (acc, doc) in FILINGS.items():
            url = f"https://www.sec.gov/Archives/edgar/data/{int(CIK)}/{acc.replace('-', '')}/{doc}"
            (R / f"{k}.txt").write_text(to_text(get(url).text), encoding="utf-8"); print(k)

    T = ["INTU", "ADBE", "SPY", "IGV", "^TNX", "HRB", "CRM", "NOW", "WDAY", "ADP", "PAYX", "MSFT"]
    px = yf.download(T, start="2014-01-01", auto_adjust=True, progress=False)["Close"]
    px.to_csv(D / "prices.csv"); print(px.tail(1).T)
    h = yf.Ticker("INTU")
    for name in ["earnings_estimate", "revenue_estimate", "eps_trend"]:
        getattr(h, name).to_csv(D / f"intu_{name}.csv")
    rows = []
    for t in ["ADBE", "HRB", "CRM", "NOW", "WDAY", "ADP", "PAYX", "MSFT"]:
        i = yf.Ticker(t).info
        rows.append(dict(ticker=t, name=i.get("shortName"), price=i.get("currentPrice"), mcap=i.get("marketCap"),
                         pe_ttm=i.get("trailingPE"), pe_fwd=i.get("forwardPE"), ev_ebitda=i.get("enterpriseToEbitda"),
                         rev_growth=i.get("revenueGrowth"), op_margin=i.get("operatingMargins"),
                         dd52=(i.get("currentPrice") or 0) / (i.get("fiftyTwoWeekHigh") or 1) - 1))
    pd.DataFrame(rows).to_csv(D / "peers.csv", index=False)
    print(pd.DataFrame(rows).round(3).to_string(index=False))

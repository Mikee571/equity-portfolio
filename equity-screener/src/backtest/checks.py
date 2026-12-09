"""
Data checks a backtest panel must pass before any result is computed from it.

The unit tests check the code's logic; these check that the data make sense.
They exist because two bugs went unnoticed for two months with every test
passing (December 2026): share counts at the wrong scale (AMD at 2.4e15 $,
ConocoPhillips negative and out of the universe) and weighted-average share
counts run through the TTM arithmetic meant for flows. Both were visible in
the data at a glance; nothing was looking.

    panel_issues(pan)        one row per problem found in a monthly panel
    weight_issues(w)         months where one name dominates a portfolio
    enforce(issues)          raise if any problem is an error, print the rest

Errors stop a run: no company has been worth more than MAX_CAP, a
market cap is never zero or negative, and the anchor companies (large,
listed throughout 2012-26) are above the $1bn floor every month they appear.
Warnings are printed and the run goes on: implied share-count jumps (real
ones happen: mergers, spin-offs) and anchors missing from the panel entirely
(a CIK change, for instance).
"""

import numpy as np
import pandas as pd

MAX_CAP = 6e12            # above any company's market cap in 2012-26 (NVDA ~5e12 in 2026)
SHARE_JUMP = 10.0         # implied share count moving this much in one month is suspect
MAX_WEIGHT = 0.25         # one name above this in a diversified portfolio is suspect

# Large US companies listed throughout 2012-26 (CIK -> ticker). Each must be
# above the $1bn floor in every month it is in the panel.
ANCHORS = {
    320193: 'AAPL', 789019: 'MSFT', 1163165: 'COP', 200406: 'JNJ', 80424: 'PG',
    104169: 'WMT', 2488: 'AMD', 21076: 'CLX', 717605: 'HXL', 93410: 'CVX', 34088: 'XOM',
}

COLUMNS = ['check', 'level', 'cik', 'date', 'value', 'detail']


def _rows(check, level, frame, value, detail=''):
    return pd.DataFrame({'check': check, 'level': level, 'cik': frame['cik'].to_numpy(),
                         'date': frame['date'].to_numpy(), 'value': np.asarray(value, dtype=float),
                         'detail': detail})


def panel_issues(pan: pd.DataFrame, min_cap: float = 1e9, anchors: dict = None) -> pd.DataFrame:
    """Problems in a monthly panel with columns cik, date, close, market_cap_basic."""
    anchors = ANCHORS if anchors is None else anchors
    p = pan[['cik', 'date', 'close', 'market_cap_basic']].sort_values(['cik', 'date'])
    cap = p['market_cap_basic']
    out = []

    big = p[cap > MAX_CAP]
    out.append(_rows('cap_too_large', 'error', big, big['market_cap_basic']))
    neg = p[(cap <= 0) & (p['close'] > 0)]
    out.append(_rows('cap_not_positive', 'error', neg, neg['market_cap_basic']))

    shares = cap / p['close']
    ratio = shares / shares.groupby(p['cik']).shift(1)
    jump = p[(ratio > SHARE_JUMP) | (ratio < 1 / SHARE_JUMP)]
    out.append(_rows('share_jump', 'warning', jump, ratio[jump.index], 'implied shares vs previous month'))

    for cik, ticker in anchors.items():
        g = p[p['cik'] == cik]
        if g.empty:
            out.append(pd.DataFrame([{'check': 'anchor_missing', 'level': 'warning', 'cik': cik,
                                      'date': pd.NaT, 'value': np.nan, 'detail': ticker}]))
            continue
        low = g[~(g['market_cap_basic'] >= min_cap)]          # NaN counts as low
        out.append(_rows('anchor_below_floor', 'error', low, low['market_cap_basic'], ticker))

    out = [o for o in out if not o.empty]
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame(columns=COLUMNS)


def weight_issues(w: pd.DataFrame, limit: float = MAX_WEIGHT, name: str = '') -> pd.DataFrame:
    """Months (rows of a date x cik weight frame) where the largest weight exceeds `limit`."""
    top = w.max(axis=1)
    bad = top[top > limit]
    if bad.empty:
        return pd.DataFrame(columns=COLUMNS)
    return pd.DataFrame({'check': 'weight_too_large', 'level': 'error', 'cik': w.loc[bad.index].idxmax(axis=1).to_numpy(),
                         'date': bad.index, 'value': bad.to_numpy(), 'detail': name})


def enforce(issues: pd.DataFrame, label: str = 'panel', raise_on_error: bool = True) -> pd.DataFrame:
    """Print a summary of `issues`; raise ValueError if any is an error."""
    if issues.empty:
        print(f"[checks] {label}: no issues")
        return issues
    summary = issues.groupby(['level', 'check']).agg(rows=('cik', 'size'), companies=('cik', 'nunique'))
    print(f"[checks] {label}:\n{summary.to_string()}")
    errors = issues[issues['level'] == 'error']
    if len(errors) and raise_on_error:
        raise ValueError(f"{label}: {len(errors)} data errors, e.g.\n{errors.head(10).to_string(index=False)}")
    return issues

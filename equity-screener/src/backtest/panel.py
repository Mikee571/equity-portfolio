"""
Monthly cross-sections in the live screener's format.

Each month-end, every company's latest public snapshot (fundamentals.as_of)
is combined with that day's price into the TradingView columns that
src/screener.py reads, so the backtest runs the live screener unchanged:
same thresholds, validation, quarantine and scoring.

Definitions (TradingView's, as far as XBRL allows; see calibrate()):
    price_earnings_ttm       close / diluted EPS TTM (NI / diluted shares where EPS
                             is not tagged); NaN when EPS <= 0
    earnings_per_share_diluted_yoy_growth_ttm
                             EPS TTM vs one year earlier, in %; NaN when the
                             earlier EPS <= 0
    price_earnings_growth_ttm  P/E / that growth; NaN when growth <= 0
    return_on_equity_fq      net income TTM / average equity (now and one
                             year earlier), in %
    debt_to_equity           total debt / equity, total debt per DEBT_VARIANT
    free_cash_flow_ttm       operating cash flow TTM - capex TTM
    market_cap_basic         close x shares outstanding (cover page, else
                             diluted weighted average; see market_cap_shares)
"""

import numpy as np
import pandas as pd

from . import fundamentals

# Chosen by calibrate() on 2026-10-07: TradingView's total debt includes
# operating lease liabilities (median ratio to TradingView 1.00 with them,
# ~0.6 without). They are on the balance sheet only since 2019 (ASC 842).
DEBT_VARIANT = 'debt_oplease'
DEBT_VARIANTS = ('debt', 'debt_oplease')

ID_COLS = ['name', 'description', 'sector', 'industry', 'country', 'exchange', 'type',
           'ticker', 'symbol', 'cik']


def debt_total(snap: pd.DataFrame, variant: str = DEBT_VARIANT) -> pd.Series:
    """Total debt (fundamentals.debt_by_date), plus operating leases under 'debt_oplease'."""
    return snap['debt'] + (snap['oplease'] if variant == 'debt_oplease' else 0)


AGREE = 3.0     # two counts this close agree
JUMP = 10.0     # a count this far from a confirmed previous one is suspect
MAX_SHARES = 5e10   # no US company has had this many shares (NVDA ~2.4e10 after its 2024 split)
CARRY_DAYS = 400                     # how stale a carried count may be


def _scale_error(a: float, b: float) -> bool:
    """a is b tagged in thousands or millions (or the other way round)."""
    r = abs(np.log10(a / b))
    return abs(r - 3) < 0.15 or abs(r - 6) < 0.15


def _far(a: float, b: float, k: float) -> bool:
    return not (b / k <= a <= b * k)


def with_mcap_shares(snapshots: pd.DataFrame) -> pd.DataFrame:
    """
    Adds `mcap_shares`, the share count for market cap, checked against the
    company's own history in filing order (point in time: only earlier
    snapshots are used).

    The cover page count (dei) is the default. Some filings tag it at the
    wrong scale (AMD 7e14 in 2012, CLX 1.3e14 in 2013, NUS 594,017 in 2012),
    and some tag the diluted weighted average in thousands, so neither can be
    trusted against the other alone. The history only gets a vote once it is
    confirmed: a cover count that agreed (within AGREE x) with the diluted
    count of the same filing or with the previous cover count. Per snapshot,
    with c = cover, d = diluted and p = the count accepted before:
        no c          -> d, unless p is confirmed and d is JUMP x away from it
                         (then p is carried)
        c agrees with d, p is missing or unconfirmed, c is within JUMP x of p,
        or there is no d to check against
                      -> c (real jumps happen: reverse mergers, IPOs)
        otherwise (confirmed p, c far from it, d present)
                      -> d if it agrees with p, else p carried
    A cover count with no diluted count to check it, exactly 1e3 or 1e6 times
    a confirmed p, is a scale error (p carried; Vivint Solar 2020). A count
    above MAX_SHARES is never used (the previous one is carried, if any).
    A filing with neither count carries the last accepted one if that came
    from a filing known at most CARRY_DAYS earlier (ExxonMobil's 2011 10-Qs
    tag no share count at all).
    """
    s = snapshots.sort_values(['cik', 'known', 'period_end'])
    out = np.full(len(s), np.nan)
    cik, cover, dil = s['cik'].to_numpy(), s['cover_shares'].to_numpy(float), s['diluted_shares'].to_numpy(float)
    known = s['known'].to_numpy('datetime64[ns]')
    prev, last, last_cover, confirmed, last_known = None, np.nan, np.nan, False, None
    for i in range(len(s)):
        if cik[i] != prev:
            prev, last, last_cover, confirmed, last_known = cik[i], np.nan, np.nan, False, None
        c, d = cover[i], dil[i]
        has_c, has_d = c > 0, d > 0          # False for NaN and for zero or negative tags
        trust = np.isnan(last) or not confirmed
        if not has_c and not has_d:
            fresh = last_known is not None and known[i] - last_known <= np.timedelta64(CARRY_DAYS, 'D')
            v = last if fresh else np.nan    # a filing with no count at all: the last one, if recent
        elif not has_c:
            v = d if has_d and (trust or not _far(d, last, JUMP)) else (last if has_d else np.nan)
        elif not has_d and not trust and _scale_error(c, last):
            v = last                         # cover alone, a thousand or a million times off
        elif (has_d and not _far(c, d, AGREE)) or trust or not _far(c, last, JUMP) or not has_d:
            v = c
        else:
            v = d if not _far(d, last, AGREE) else last
        if v > MAX_SHARES:                   # impossible count: a scale error
            v = last
        out[i] = v
        if has_c and v == c and ((has_d and not _far(c, d, AGREE))
                                 or (last_cover > 0 and not _far(c, last_cover, AGREE))):
            confirmed = True
        if not np.isnan(v):
            if has_c or has_d:
                last_known = known[i]
            last = v
        if has_c:
            last_cover = c
    return snapshots.assign(mcap_shares=pd.Series(out, index=s.index).reindex(snapshots.index))


def market_cap_shares(snap: pd.DataFrame) -> pd.Series:
    """`mcap_shares` (with_mcap_shares) when present, else cover page count, else diluted average."""
    if 'mcap_shares' in snap:
        return snap['mcap_shares']
    return snap['cover_shares'].fillna(snap['diluted_shares'])


def tradingview_columns(snap: pd.DataFrame, close: pd.Series,
                        debt_variant: str = DEBT_VARIANT) -> pd.DataFrame:
    """
    The screener's input columns from snapshots (index = cik) and a close
    price per cik (today's share basis).
    """
    close = close.reindex(snap.index)
    # EPS from net income / diluted shares where the company does not tag
    # EPS (multi-class issuers report it per class, a dimension the SEC's
    # company facts leave out; some tag it in the 10-K only).
    eps = snap['eps'].fillna(snap['ni'] / snap['diluted_shares'])
    eps_prev = snap['eps_prev'].fillna(snap['ni_prev'] / snap['diluted_shares_prev'])
    pe = (close / eps).where(eps > 0)
    growth = ((eps / eps_prev - 1) * 100).where(eps_prev > 0)
    peg = (pe / growth).where(growth > 0)
    avg_equity = (snap['equity'] + snap['equity_prev'].fillna(snap['equity'])) / 2
    shares = market_cap_shares(snap)
    return pd.DataFrame({
        'close': close,
        'market_cap_basic': close * shares,
        'price_earnings_ttm': pe,
        'return_on_equity_fq': snap['ni'] / avg_equity * 100,
        'debt_to_equity': debt_total(snap, debt_variant) / snap['equity'],
        'price_earnings_growth_ttm': peg,
        'free_cash_flow_ttm': snap['cfo'] - snap['capex'],
        'net_income_ttm': snap['ni'],
        'cash_f_operating_activities_ttm': snap['cfo'],
        'total_equity_fq': snap['equity_total'],
        'earnings_per_share_diluted_yoy_growth_ttm': growth,
        'period_end': snap['period_end'],
        'known': snap['known'],
        'capex_reported': snap['capex_reported'],
    }, index=snap.index)


def cross_section(snapshots: pd.DataFrame, date, close_by_cik: pd.Series,
                  universe: pd.DataFrame, debt_variant: str = DEBT_VARIANT) -> pd.DataFrame:
    """One date's cross-section: identity columns + screener inputs, one row per company."""
    if 'mcap_shares' not in snapshots:
        snapshots = with_mcap_shares(snapshots)
    snap = fundamentals.as_of(snapshots, date)
    cols = tradingview_columns(snap, close_by_cik, debt_variant)
    ident = universe[ID_COLS].set_index('cik')
    out = ident.join(cols, how='inner')
    out = out[out['close'].notna()]
    return out.reset_index()


def calibrate(snapshots: pd.DataFrame, universe: pd.DataFrame, close_by_cik: pd.Series,
              date) -> pd.DataFrame:
    """
    Reconstructed factors vs TradingView's current values for the same
    companies (universe holds TradingView's fields as fetched today).
    One row per factor: coverage, rank correlation, median ratio, share of
    companies within 10% and 25%, and agreement on the screener threshold.
    """
    from .. import config  # thresholds of the live screener
    tv = universe.set_index('cik')
    rows = []
    for variant in DEBT_VARIANTS:
        rec = tradingview_columns(fundamentals.as_of(with_mcap_shares(snapshots), date), close_by_cik, variant)
        both = rec.join(tv, how='inner', rsuffix='_tv')
        checks = {
            'market_cap_basic': lambda x: x > config.MARKET_CAP_MIN,
            'price_earnings_ttm': lambda x: (x > 0) & (x < config.PE_MAX),
            'return_on_equity_fq': lambda x: x > config.ROE_MIN,
            'debt_to_equity': lambda x: x < config.DE_MAX,
            'price_earnings_growth_ttm': lambda x: (x > 0) & (x < config.PEG_MAX),
            'free_cash_flow_ttm': lambda x: x > config.FCF_MIN,
        }
        for field, passes in checks.items():
            if variant != DEBT_VARIANTS[0] and field != 'debt_to_equity':
                continue
            a, b = both[field], both[f'{field}_tv']
            ok = a.notna() & b.notna()
            ratio = (a[ok] / b[ok]).replace([np.inf, -np.inf], np.nan)
            rows.append({
                'factor': field if field != 'debt_to_equity' else f'debt_to_equity [{variant}]',
                'n_tv': int(b.notna().sum()),
                'coverage': ok.sum() / max(b.notna().sum(), 1),
                'rank_corr': a[ok].rank().corr(b[ok].rank()),
                'median_ratio': ratio.median(),
                'within_10pct': ((ratio - 1).abs() <= 0.10).mean(),
                'within_25pct': ((ratio - 1).abs() <= 0.25).mean(),
                'threshold_agree': (passes(a[ok]) == passes(b[ok])).mean(),
            })
    return pd.DataFrame(rows)

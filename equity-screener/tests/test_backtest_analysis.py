"""
Backtest statistics and portfolio accounting (src/backtest/analysis.py,
src/backtest/panel.py). No network.

Run with:
    python -m pytest tests/ -v
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd
import pytest

from src.backtest import analysis, panel


def test_rank_ic_is_spearman():
    x = pd.Series([1, 2, 3, 4, 5, 6, 7, 8, 9, 10.0])
    assert analysis.rank_ic(x, x ** 3) == pytest.approx(1.0)
    assert analysis.rank_ic(x, -x) == pytest.approx(-1.0)
    assert np.isnan(analysis.rank_ic(x[:5], x[:5]))      # fewer than 10 names


def test_newey_west_matches_plain_t_without_lags():
    rng = np.random.default_rng(0)
    s = pd.Series(rng.normal(0.01, 0.05, 200))
    plain = s.mean() / (s.std(ddof=0) / np.sqrt(len(s)))
    assert analysis.newey_west_t(s, 0) == pytest.approx(plain)


def test_newey_west_penalises_autocorrelation():
    # Overlapping 12-month sums of iid noise: lags shrink the t-stat
    rng = np.random.default_rng(1)
    s = pd.Series(rng.normal(0.01, 0.05, 400)).rolling(12).sum().dropna()
    assert abs(analysis.newey_west_t(s, 11)) < abs(analysis.newey_west_t(s, 0))


def test_portfolio_returns_equal_weight_and_turnover():
    dates = pd.date_range('2020-01-31', periods=3, freq='ME')
    w = pd.DataFrame({1: [0.5, 0.5, 0.0], 2: [0.5, 0.5, 1.0]}, index=dates)
    r = pd.DataFrame({1: [0.10, 0.0, 0.0], 2: [-0.10, 0.0, 0.0]}, index=dates)
    out = analysis.portfolio_returns(w, r)
    # Return earned after Jan 31 is booked at Feb end
    assert out.index[0] == pd.Timestamp('2020-02-29')
    assert out['gross'].iloc[0] == pytest.approx(0.0)
    # Feb: drifted to 0.55 / 0.45, rebalanced back to 0.5 / 0.5 -> 10% traded, 5% one-way
    assert out['turnover'].iloc[1] == pytest.approx(0.05)
    # First month: buying the whole portfolio costs one side on 100%
    assert out['net'].iloc[0] == pytest.approx(-analysis.COST_PER_SIDE)


def test_holdings_top_n_and_universe_weights():
    d = pd.Timestamp('2020-01-31')
    ranked = pd.DataFrame({'date': d, 'cik': [1, 2, 3], 'rank': [1, 2, 3]})
    uni = pd.DataFrame({'date': d, 'cik': [1, 2, 3, 4]})
    h = analysis.holdings(ranked, uni, top_n=2)
    assert h['screen_top2'].loc[d].tolist() == [0.5, 0.5]
    assert h['universe_ew'].loc[d].sum() == pytest.approx(1.0)


def test_survivorship_share():
    pf = pd.DataFrame({'cik': [1, 2, 3, 1], 'val': [2e9, 3e9, 5e8, 2e9],
                       'filed': pd.to_datetime(['2014-03-01', '2014-03-01', '2014-03-01', '2014-09-01']),
                       'end': pd.to_datetime(['2013-06-30'] * 4)})
    out = analysis.survivorship(pf, listed_ciks={1})
    assert out.loc[2014, 'companies'] == 2            # cik 3 below $1B; cik 1 counted once
    assert out.loc[2014, 'share_still_listed'] == 0.5


def test_tradingview_columns_definitions():
    snap = pd.DataFrame({
        'eps': [2.0, -1.0], 'eps_prev': [1.6, 1.0], 'ni': [200.0, -100.0],
        'equity': [1000.0, 500.0], 'equity_prev': [600.0, np.nan], 'equity_total': [1100.0, 500.0],
        'debt': [300.0, 0.0], 'oplease': [100.0, 0.0], 'cfo': [250.0, 10.0], 'capex': [50.0, 20.0],
        'cover_shares': [100.0, np.nan], 'diluted_shares': [101.0, 100.0],
        'ni_prev': [160.0, 100.0], 'diluted_shares_prev': [100.0, 100.0],
        'period_end': pd.Timestamp('2025-12-31'), 'known': pd.Timestamp('2026-02-01'),
        'capex_reported': True,
    }, index=[10, 20])
    out = panel.tradingview_columns(snap, pd.Series({10: 30.0, 20: 5.0}))
    a = out.loc[10]
    assert a['price_earnings_ttm'] == 15
    assert a['earnings_per_share_diluted_yoy_growth_ttm'] == pytest.approx(25)
    assert a['price_earnings_growth_ttm'] == pytest.approx(0.6)
    assert a['return_on_equity_fq'] == pytest.approx(25)          # 200 / avg(1000, 600)
    assert a['debt_to_equity'] == pytest.approx(0.4)              # (300 + 100) / 1000
    assert a['free_cash_flow_ttm'] == 200
    assert a['market_cap_basic'] == 3000                          # cover-page shares
    b = out.loc[20]
    assert np.isnan(b['price_earnings_ttm'])                      # loss-making
    assert b['market_cap_basic'] == 500                           # falls back to diluted shares


def test_mcap_shares_checks_against_company_history():
    t = pd.Timestamp
    snaps = pd.DataFrame({
        'cik': [1] * 5 + [2] * 3,
        'known': [t('2012-01-01'), t('2012-04-01'), t('2012-07-01'), t('2012-10-01'), t('2013-01-01'),
                  t('2012-01-01'), t('2012-04-01'), t('2012-07-01')],
        'period_end': [t('2011-12-31'), t('2012-03-31'), t('2012-06-30'), t('2012-09-30'), t('2012-12-31'),
                       t('2011-12-31'), t('2012-03-31'), t('2012-06-30')],
        # cik 1: AMD-like cover x1e6 in one filing, then a filing with neither usable
        'cover_shares': [7.0e8, 7.0e14, 7.1e8, 7.1e14, np.nan,
                         # cik 2: diluted average tagged in thousands; cover is right
                         5.0e8, 5.1e8, 5.0e6],
        'diluted_shares': [7.0e8, 7.0e8, 7.1e8, 7.1e11, 7.2e8,
                           5.0e5, 5.1e5, 5.0e5],
    })
    s = panel.with_mcap_shares(snaps)['mcap_shares'].to_numpy()
    assert s[0] == 7.0e8
    assert s[1] == 7.0e8          # cover x1e6 jumps from history; diluted agrees with history
    assert s[2] == 7.1e8
    assert s[3] == 7.1e8          # both wrong: previous count carried
    assert s[4] == 7.2e8          # no cover: diluted
    assert s[5] == 5.0e8          # first filing, sources disagree: cover
    assert s[6] == 5.1e8          # cover consistent with history, diluted in thousands ignored
    assert s[7] == 5.1e8          # cover /100 and diluted off: carried


def test_mcap_shares_recovers_from_a_bad_start():
    t = pd.Timestamp
    snaps = pd.DataFrame({
        'cik': [3, 3, 3],
        'known': [t('2020-01-01'), t('2020-04-01'), t('2020-07-01')],
        'period_end': [t('2019-12-31'), t('2020-03-31'), t('2020-06-30')],
        # no cover at first, diluted in thousands; then the cover is filed twice
        'cover_shares': [np.nan, 2.7e8, 2.7e8],
        'diluted_shares': [2.9e5, 2.9e5, 2.9e5],
    })
    s = panel.with_mcap_shares(snaps)['mcap_shares'].to_numpy()
    assert s[0] == 2.9e5          # nothing better to go on
    assert s[1] == 2.7e8          # history never confirmed by a cover: no veto
    assert s[2] == 2.7e8


def test_mcap_shares_ignores_repeated_wrong_cover_after_confirmed_history():
    t = pd.Timestamp
    snaps = pd.DataFrame({
        'cik': [4, 4, 4, 4],
        'known': [t('2024-04-22'), t('2024-07-18'), t('2024-10-21'), t('2025-07-24')],
        'period_end': [t('2024-03-31'), t('2024-06-30'), t('2024-09-30'), t('2025-06-30')],
        # Hexcel-like: two filings in a row with the cover x1e6
        'cover_shares': [8.31e7, 8.17e13, 8.10e13, 7.96e7],
        'diluted_shares': [8.48e7, 8.40e7, 8.33e7, 8.01e7],
    })
    s = panel.with_mcap_shares(snaps)['mcap_shares'].to_numpy()
    assert list(s) == [8.31e7, 8.40e7, 8.33e7, 7.96e7]


def test_mcap_shares_accepts_a_real_jump_without_diluted_count():
    t = pd.Timestamp
    snaps = pd.DataFrame({
        'cik': [5, 5, 5],
        'known': [t('2024-04-25'), t('2026-03-12'), t('2026-05-13')],
        'period_end': [t('2024-03-31'), t('2025-12-31'), t('2026-03-31')],
        # ORKA-like reverse merger: x40 in shares and no diluted count to check against
        'cover_shares': [1.209e6, 4.95e7, 6.03e7],
        'diluted_shares': [1.209e6, np.nan, np.nan],
    })
    s = panel.with_mcap_shares(snaps)['mcap_shares'].to_numpy()
    assert list(s) == [1.209e6, 4.95e7, 6.03e7]


def test_mcap_shares_diluted_only_filing_is_checked_against_confirmed_history():
    t = pd.Timestamp
    snaps = pd.DataFrame({
        'cik': [6, 6, 6, 6],
        'known': [t('2023-03-07'), t('2023-05-02'), t('2023-11-01'), t('2024-05-01')],
        'period_end': [t('2022-12-31'), t('2023-03-31'), t('2023-09-29'), t('2024-03-29')],
        # ESAB-like: diluted count x1000 in filings without a cover count
        'cover_shares': [6.02e7, np.nan, np.nan, 6.04e7],
        'diluted_shares': [6.01e7, 6.015e10, 6.015e10, 6.12e7],
    })
    s = panel.with_mcap_shares(snaps)['mcap_shares'].to_numpy()
    assert list(s) == [6.02e7, 6.02e7, 6.02e7, 6.04e7]


def test_mcap_shares_absurd_first_cover_does_not_stick():
    t = pd.Timestamp
    snaps = pd.DataFrame({
        'cik': [7, 7, 7],
        'known': [t('2011-02-23'), t('2011-02-24'), t('2011-05-05')],
        'period_end': [t('2010-06-30'), t('2010-09-30'), t('2011-03-31')],
        'cover_shares': [9.0, 6.18e7, np.nan],           # NUS-like first cover of 9 shares
        'diluted_shares': [6.56e7, 6.51e7, 6.38e7],
    })
    s = panel.with_mcap_shares(snaps)['mcap_shares'].to_numpy()
    assert list(s) == [9.0, 6.18e7, 6.38e7]


def test_eps_falls_back_to_net_income_per_diluted_share():
    snap = pd.DataFrame({
        'eps': [np.nan], 'eps_prev': [np.nan], 'ni': [200.0], 'ni_prev': [100.0],
        'diluted_shares': [100.0], 'diluted_shares_prev': [100.0],
        'equity': [1000.0], 'equity_prev': [1000.0], 'equity_total': [1000.0],
        'debt': [0.0], 'oplease': [0.0], 'cfo': [1.0], 'capex': [0.0],
        'cover_shares': [100.0], 'period_end': pd.Timestamp('2025-12-31'),
        'known': pd.Timestamp('2026-02-01'), 'capex_reported': True,
    }, index=[1])
    out = panel.tradingview_columns(snap, pd.Series({1: 20.0}))
    assert out.loc[1, 'price_earnings_ttm'] == 10                 # 20 / (200 / 100)
    assert out.loc[1, 'earnings_per_share_diluted_yoy_growth_ttm'] == pytest.approx(100)


def test_periods_split_in_three():
    idx = pd.date_range('2012-02-29', periods=12, freq='ME')
    p = analysis.periods(idx)
    assert list(p)[1:] == ['2012-02..2012-05', '2012-06..2012-09', '2012-10..2013-01']
    assert p['full'] == (idx[0], idx[-1])


def test_month_ends_exclude_the_current_partial_month():
    daily = pd.bdate_range('2026-08-03', '2026-10-07')
    assert analysis.month_ends(daily, start='2026-08-31')[-1] == pd.Timestamp('2026-09-30')


def test_last_month_without_returns_is_dropped():
    dates = pd.date_range('2020-01-31', periods=2, freq='ME')
    w = pd.DataFrame({1: [1.0, 1.0]}, index=dates)
    r = pd.DataFrame({1: [0.05, np.nan]}, index=dates)
    out = analysis.portfolio_returns(w, r)
    assert len(out) == 1 and out['gross'].iloc[0] == pytest.approx(0.05)


# ---------------------------------------------------------------- weights study

from src.backtest import weights


def test_top_n_ranks_by_weighted_z():
    z = np.array([[1.0, 0, 0, 0, 0], [0, 2.0, 0, 0, 0], [0, 0, 0, 0, 3.0]])
    groups = [(pd.Timestamp('2020-01-31'), z, np.array([0.1, 0.2, 0.3]), np.array([1, 2, 3]))]
    w = np.array([1.0, 0, 0, 0, 0])
    ret, picks = weights.top_n(groups, w, n=1)
    assert picks == [{1}] and ret.iloc[0] == pytest.approx(0.1)
    ret, picks = weights.top_n(groups, np.full(5, 0.2), n=2)
    assert picks == [{2, 3}] and ret.iloc[0] == pytest.approx(0.25)


def test_no_roe_alternative_sums_to_one():
    w = weights.ALTERNATIVES['no_roe']
    assert w.sum() == pytest.approx(1.0)
    assert w[weights.FACTORS.index('roe')] == 0


def test_mcap_shares_rejects_lone_cover_scale_error():
    """Vivint Solar 2020: a confirmed history, then a cover count 1,000x off with no diluted count."""
    snaps = pd.DataFrame({
        'cik': 1, 'known': pd.to_datetime(['2020-03-10', '2020-05-07', '2020-08-05']),
        'period_end': pd.to_datetime(['2019-12-31', '2020-03-31', '2020-06-30']),
        'cover_shares': [1.24e8, 1.25e8, 1.254e11], 'diluted_shares': [1.22e8, float('nan'), float('nan')]})
    out = panel.with_mcap_shares(snaps)
    assert out['mcap_shares'].iloc[-1] == 1.25e8


def test_mcap_shares_ignores_impossible_counts():
    snaps = pd.DataFrame({
        'cik': 1, 'known': pd.to_datetime(['2020-02-01', '2020-05-01']),
        'period_end': pd.to_datetime(['2019-12-31', '2020-03-31']),
        'cover_shares': [float('nan'), float('nan')], 'diluted_shares': [5.9e12, 5.85e6]})
    out = panel.with_mcap_shares(snaps)
    assert np.isnan(out['mcap_shares'].iloc[0]) and out['mcap_shares'].iloc[1] == 5.85e6


def test_month_end_drops_partial_final_month():
    from src.backtest import prices
    idx = pd.bdate_range('2026-08-03', '2026-10-07')
    m = prices.month_end(pd.DataFrame({'x': range(len(idx))}, index=idx))
    assert m.index[-1] == pd.Timestamp('2026-09-30')
    idx2 = pd.bdate_range('2026-08-03', '2026-09-29')          # one business day short: still complete
    assert prices.month_end(pd.DataFrame({'x': range(len(idx2))}, index=idx2)).index[-1] == pd.Timestamp('2026-09-30')
    idx3 = pd.bdate_range('2026-08-03', '2026-09-30')
    assert len(prices.month_end(pd.DataFrame({'x': range(len(idx3))}, index=idx3))) == 2


def test_successor_holding_company_maps_to_predecessor():
    from src.backtest import universe
    u = pd.DataFrame({'symbol': ['XOM', 'AAPL'], 'cik': [2115436, 320193]})
    assert universe.use_predecessors(u)['cik'].tolist() == [34088, 320193]


def test_filing_without_any_count_carries_recent_one():
    from src.backtest import panel
    s = pd.DataFrame({'cik': [1, 1, 1], 'period_end': pd.to_datetime(['2010-12-31', '2011-09-30', '2013-09-30']),
                      'known': pd.to_datetime(['2011-02-25', '2011-11-03', '2013-11-03']),
                      'cover_shares': [4.9e9, np.nan, np.nan], 'diluted_shares': [np.nan, np.nan, np.nan]})
    out = panel.with_mcap_shares(s)['mcap_shares'].tolist()
    assert out[0] == 4.9e9 and out[1] == 4.9e9 and np.isnan(out[2])   # the third is too stale

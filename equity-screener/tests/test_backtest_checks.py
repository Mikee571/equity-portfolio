"""
Data checks on backtest panels (src/backtest/checks.py). No network.

Run with:
    python -m pytest tests/ -v
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import pytest

from src.backtest import checks

D = pd.to_datetime(['2012-08-31', '2012-09-30', '2012-10-31'])


def panel(cik, caps, closes=(10.0, 10.0, 10.0)):
    return pd.DataFrame({'cik': cik, 'date': D, 'close': list(closes), 'market_cap_basic': list(caps)})


def test_clean_panel_has_no_issues():
    pan = panel(1, [5e9, 5.1e9, 5.2e9])
    assert checks.panel_issues(pan, anchors={}).empty


def test_absurd_cap_is_an_error_and_also_a_share_jump():
    pan = panel(2488, [1.5e9, 2.4e15, 1.4e9])          # AMD, August-October 2012
    out = checks.panel_issues(pan, anchors={})
    assert set(out['check']) == {'cap_too_large', 'share_jump'}
    with pytest.raises(ValueError):
        checks.enforce(out)


def test_negative_cap_is_an_error():
    out = checks.panel_issues(panel(5, [2e9, -2.7e8, 2e9]), anchors={})
    assert 'cap_not_positive' in set(out['check'])


def test_anchor_below_floor_or_missing_cap_is_an_error():
    pan = panel(1163165, [7e10, 9e7, float('nan')])        # COP with diluted shares in thousands
    out = checks.panel_issues(pan, anchors={1163165: 'COP'})
    low = out[out['check'] == 'anchor_below_floor']
    assert len(low) == 2 and set(low['level']) == {'error'}


def test_missing_anchor_is_only_a_warning():
    out = checks.panel_issues(panel(1, [5e9, 5e9, 5e9]), anchors={34088: 'XOM'})
    assert list(out['check']) == ['anchor_missing'] and list(out['level']) == ['warning']
    checks.enforce(out)                                  # does not raise


def test_dominant_weight_is_flagged():
    w = pd.DataFrame({1: [0.5, 0.999], 2: [0.5, 0.001]}, index=D[:2])
    out = checks.weight_issues(w, limit=0.6, name='vw')
    assert list(out['date']) == [D[1]] and list(out['cik']) == [1]

from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest

from panel import EVENTS, build_panel, event_study, fit


def test_mock_inputs():
    history = pd.DataFrame({
        "country": ["A"] * 3,
        "approval_date": pd.to_datetime(["2001-12-01", "2001-12-02", "2003-01-01"]),
        "expiry_date": pd.to_datetime(["2002-01-01", "2001-12-03", "2003-12-31"]),
    })
    wdi = pd.DataFrame(dict(year=range(2000, 2005), gdp_usd=200,
                            ext_debt_service_usd=4, poverty_national_pct=[1, None, None, 2, None]))
    with patch("panel.pd.read_csv", side_effect=[history, wdi]):
        df = build_panel(countries=["A"])
    assert df.programme.tolist() == [0, 1, 1, 1, 0]
    assert df.debt_service_pct_gdp.eq(2).all()
    assert df.poverty_national_pct.count() == 2
    assert df[EVENTS[0]].sum() == 2
    assert df.loc[("A", 2002), [EVENTS[-1], EVENTS[1]]].sum() == 2


def test_synthetic_fixed_effects_and_calendar_lead():
    index = pd.MultiIndex.from_product([range(6), range(20)], names=["country", "year"])
    df = index.to_frame(index=False)
    rng = np.random.default_rng(42)
    df["programme"] = rng.integers(2, size=len(df))
    df["poverty"] = df.country + df.year + 3 * df.groupby("country").programme.shift()
    df.loc[4, "poverty"] = np.nan
    df = df.set_index(["country", "year"]).drop((1, 8))
    result = fit(df, "poverty", ["programme"], 1)
    assert result.params.programme == pytest.approx(3)
    assert result.nobs == 6 * 19 - 3
    assert result.cov_type == "cluster"
    assert result.n_groups == 6
    assert result.df_resid_inference == 5


def test_event_contrast_with_overlaps():
    index = pd.MultiIndex.from_product([range(6), range(20)], names=["country", "year"])
    df = index.to_frame(index=False)
    df["growth"] = df.country + df.year
    for k, term in EVENTS.items():
        df[term] = ((df.year - k - df.country) % 11).isin([0, 3]).astype(int)
        df["growth"] += (k + 5) * df[term]
    result = event_study(df.set_index(["country", "year"]), "growth")
    for k, term in EVENTS.items():
        if k != -1:
            assert result.params[term] == pytest.approx(k + 1)

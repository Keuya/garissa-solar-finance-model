import pytest

from model.assumptions import BASE, DOWNSIDE, SCENARIOS
from model.engine import build_cashflows, metrics
from model.sizing import breakeven_tariff, max_gearing


def test_base_case_matches_published_headlines():
    m = metrics(BASE)
    assert m["Equity IRR"] == pytest.approx(0.294, abs=0.002)
    assert m["Min DSCR"] == pytest.approx(1.61, abs=0.01)
    assert m["LLCR"] == pytest.approx(1.93, abs=0.01)


def test_debt_is_fully_repaid_within_tenor():
    for a in SCENARIOS.values():
        df = build_cashflows(a)
        assert df["principal"].sum() == pytest.approx(df.attrs["debt"], rel=1e-6)
        assert (df.loc[df["year"] > a.debt_tenor_yrs, "debt_service"] == 0).all()


def test_downside_breaches_one_at_seventy_percent_gearing():
    assert metrics(DOWNSIDE)["Min DSCR"] < 1.0


def test_more_debt_means_lower_min_dscr():
    low = metrics(BASE.scale(gearing=0.5))["Min DSCR"]
    high = metrics(BASE.scale(gearing=0.7))["Min DSCR"]
    assert low > high


def test_max_gearing_holds_the_target():
    g = max_gearing(DOWNSIDE, 1.20)
    assert 0.0 < g < 0.70
    assert metrics(DOWNSIDE.scale(gearing=g))["Min DSCR"] == pytest.approx(1.20, abs=0.005)


def test_breakeven_tariff_holds_the_target():
    t = breakeven_tariff(DOWNSIDE, 1.20)
    assert metrics(DOWNSIDE.scale(tariff_usd_kwh=t))["Min DSCR"] == pytest.approx(1.20, abs=0.005)

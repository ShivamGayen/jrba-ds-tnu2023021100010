import pandas as pd
import pytest
from pathlib import Path
import shutil

import abtest
import analysis
import forecast
import stats_utils


@pytest.fixture(scope="module")
def orders():
    return analysis.clean_orders(analysis.load_raw("data/orders.csv"))


def test_clean_orders_row_count(orders):
    assert len(orders) == 1196


def test_pct_change_uses_old_value():
    assert stats_utils.pct_change(200, 250) == 25.0


def test_sample_size_per_group():
    assert abtest.sample_size_per_group(0.04, 0.008) == 10317


def test_forecast_split():
    train, test = forecast.time_split(forecast.load_weekly())
    assert (len(train), len(test)) == (88, 16)


# my own tests below
def test_pct_change_decrease_and_zero_old():
    assert stats_utils.pct_change(250, 200) == -20.0
    with pytest.raises(ZeroDivisionError):
        stats_utils.pct_change(0, 100)


def test_sample_std_uses_n_minus_one():
    assert stats_utils.sample_std([2, 4, 4, 4, 5, 5, 7, 9]) == 2.138


def test_sample_std_single_value_raises():
    with pytest.raises(ZeroDivisionError):
        stats_utils.sample_std([10])


def test_proportion_ci_and_zero_n():
    assert stats_utils.proportion_ci(48, 1200) == (0.0289, 0.0511)
    with pytest.raises(ZeroDivisionError):
        stats_utils.proportion_ci(1, 0)


def test_two_sided_p_signs_and_zero():
    assert stats_utils.two_sided_p(1.96) == 0.05
    assert stats_utils.two_sided_p(-2.896) == 0.0038
    assert stats_utils.two_sided_p(0) == 1.0


def test_bonferroni_multiplies_and_caps_at_one():
    assert stats_utils.bonferroni([0.0001, 0.1343, 0.0384]) == [0.0003, 0.4029, 0.1152]
    assert stats_utils.bonferroni([0.02, 0.5]) == [0.04, 1.0]


def test_mape_skips_zero_actuals():
    assert stats_utils.mape([100, 0, 200], [90, 5, 230]) == 12.5


def test_clean_orders_immutability_and_types():
    raw = analysis.load_raw("data/orders.csv")
    raw_copy = raw.copy(deep=True)
    cleaned = analysis.clean_orders(raw)

    assert raw.equals(raw_copy)
    assert len(cleaned) == 1196
    assert set(cleaned["payment"]) == {"CARD", "COD", "UPI"}
    assert pd.api.types.is_datetime64_any_dtype(cleaned["order_date"])
    assert int(cleaned.loc[0, "revenue"]) == 500


def test_kpis_and_late_rate_table(orders):
    metrics = analysis.kpis(orders)
    assert metrics == {
        "orders": 1196,
        "customers": 329,
        "revenue": 2926610,
        "aov": 2447.0,
        "repeat_customer_pct": 65.3,
        "late_pct": 13.0,
        "return_pct": 5.9,
    }

    tbl = analysis.late_rate_table(orders)
    assert list(tbl.loc["SwiftShip"]) == [4.6, 10.3, 23.0, 15.9]
    assert list(tbl.loc["Vel Couriers"]) == [7.0, 15.0, 33.3, 10.8]


def test_run_queries_returns_all_four(orders):
    queries = analysis.run_queries(orders, "queries.sql")
    assert set(queries.keys()) == {
        "revenue_by_category",
        "top_customers",
        "monthly_summary",
        "late_by_courier_zone",
    }
    assert list(queries["revenue_by_category"].iloc[0]) == ["Saree", 558, 2225800]
    assert len(queries["top_customers"]) == 5


def test_analysis_main_prints_six_lines_in_tmp_path(capsys, tmp_path, monkeypatch):
    repo_root = Path(__file__).resolve().parent.parent
    shutil.copytree(repo_root / "data", tmp_path / "data")
    shutil.copy2(repo_root / "queries.sql", tmp_path / "queries.sql")
    monkeypatch.chdir(tmp_path)

    exit_code = analysis.main(["data/orders.csv"])
    out_lines = capsys.readouterr().out.strip().splitlines()

    assert exit_code == 0
    assert len(out_lines) == 6
    assert out_lines[0] == "Raw rows: 1212"
    assert out_lines[1] == "Clean rows: 1196"
    assert (tmp_path / "out" / "orders_clean.csv").exists()
    assert (tmp_path / "out" / "monthly_revenue.png").exists()
    assert (tmp_path / "out" / "late_by_courier.png").exists()


def test_abtest_srm_proportion_and_revenue():
    assert abtest.srm_check(5000, 5300) == 0.0031
    prop = abtest.proportion_test(200, 5000, 250, 5000)
    assert prop["diff"] == 0.01
    assert prop["z"] == 2.412
    assert prop["p_value"] == 0.0159

    exp_df = abtest.load_experiment("data/experiment.csv")
    rev = abtest.revenue_test(exp_df)
    assert rev["mean_a"] == 78.45
    assert rev["mean_b"] == 81.56
    assert rev["p_value"] == 0.5886


def test_abtest_segment_report_bonferroni():
    exp_df = abtest.load_experiment("data/experiment.csv")
    seg = abtest.segment_report(exp_df, by="device")
    assert list(seg.index) == ["Android", "Desktop", "iOS"]
    assert seg.loc["iOS", "p_bonferroni"] == 0.1152


def test_forecast_metrics_and_pongal_what_if():
    assert forecast.mae([10, 20], [12, 17]) == 2.5
    assert forecast.mape([100, 200], [110, 180]) == 10.0

    weekly_df = forecast.load_weekly("data/weekly_orders.csv")
    train, test = forecast.time_split(weekly_df, test_weeks=16)
    base = forecast.baseline_forecast(train, test)
    assert len(base) == 16
    assert forecast.mae(test["orders"], base) == 94.1

    full_model = forecast.fit_model(weekly_df, forecast.FORMULA)
    assert forecast.what_if(full_model, 107, 1, 25, 15) == (721, 680, 761)
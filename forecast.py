import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

FORMULA = "orders ~ week_no + festival + ad_spend_k + discount_pct"
NO_FESTIVAL = "orders ~ week_no + ad_spend_k + discount_pct"


def load_weekly(path="data/weekly_orders.csv"):
    """Load weekly orders data and add 1-based week_no trend column."""
    df = pd.read_csv(path, parse_dates=["week_start"])
    df = df.sort_values("week_start").reset_index(drop=True)
    df["week_no"] = np.arange(1, len(df) + 1)
    return df


# AI-assisted (Gemini), checked by me
def time_split(df, test_weeks=16):
    """Split time-series DataFrame chronologically into (train, test) without shuffling."""
    split_idx = len(df) - test_weeks
    train = df.iloc[:split_idx].copy()
    test = df.iloc[split_idx:].copy()
    return train, test


def fit_model(train, formula=FORMULA):
    """Fit an OLS regression model on the training set."""
    return smf.ols(formula, data=train).fit()


# AI-assisted (Gemini), checked by me
def coef_table(results):
    """Return a DataFrame of OLS coefficients, 95% CIs, and p-values rounded to 3 decimals."""
    conf = results.conf_int()
    tbl = pd.DataFrame(
        {
            "coef": results.params,
            "ci_low": conf[0],
            "ci_high": conf[1],
            "p_value": results.pvalues,
        }
    )
    return tbl.round(3)


# AI-assisted (Gemini), checked by me
def baseline_forecast(train, test):
    """Predict the mean of the last 8 training weeks for every row in test."""
    last_8_mean = float(train["orders"].iloc[-8:].mean())
    return pd.Series(last_8_mean, index=test.index, name="baseline")


# AI-assisted (Gemini), checked by me
def mae(actual, predicted):
    """Mean Absolute Error rounded to 1 decimal place."""
    actual_arr = np.asarray(actual, dtype=float)
    pred_arr = np.asarray(predicted, dtype=float)
    return round(float(np.mean(np.abs(actual_arr - pred_arr))), 1)


# AI-assisted (Gemini), checked by me
def mape(actual, predicted):
    """Mean Absolute Percentage Error (%) rounded to 1 decimal place."""
    actual_arr = np.asarray(actual, dtype=float)
    pred_arr = np.asarray(predicted, dtype=float)
    return round(float(np.mean(np.abs(actual_arr - pred_arr) / np.abs(actual_arr)) * 100.0), 1)


# AI-assisted (Gemini), checked by me
def what_if(results, week_no, festival, ad_spend_k, discount_pct):
    """Forecast a single week and return (forecast, low, high) 95% prediction interval."""
    row = pd.DataFrame(
        [
            {
                "week_no": week_no,
                "festival": festival,
                "ad_spend_k": ad_spend_k,
                "discount_pct": discount_pct,
            }
        ]
    )
    pred = results.get_prediction(row).summary_frame(alpha=0.05).iloc[0]
    return (
        int(round(float(pred["mean"]))),
        int(round(float(pred["obs_ci_lower"]))),
        int(round(float(pred["obs_ci_upper"]))),
    )


# AI-assisted (Gemini), checked by me
def _save_forecast_chart(df, train, test, test_pred, base_pred, out_dir):
    """Save out/forecast.png showing actuals, model test forecast, and baseline."""
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(df["week_start"], df["orders"], label="Actual orders", color="#1f4e78", linewidth=1.8)
    ax.plot(
        test["week_start"],
        test_pred,
        label="OLS model forecast (test)",
        color="#d95f02",
        linewidth=2.0,
        marker="o",
        markersize=4,
    )
    ax.plot(
        test["week_start"],
        base_pred,
        label="8-week baseline (test)",
        color="#666666",
        linestyle="--",
        linewidth=1.6,
    )
    ax.axvline(test["week_start"].iloc[0], color="#888888", linestyle=":", linewidth=1.2)
    ax.set_title("Weekly Orders: Actuals vs OLS Forecast and Baseline")
    ax.set_xlabel("Week Start")
    ax.set_ylabel("Orders")
    ax.legend()
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    fig.savefig(out_dir / "forecast.png", dpi=150)
    plt.close(fig)


# AI-assisted (Gemini), checked by me
def main(argv=None):
    """Run Task 3 forecasting pipeline, print metrics/Pongal forecast, and save chart."""
    if argv is None:
        argv = sys.argv[1:]
    path = argv[0] if argv else "data/weekly_orders.csv"

    df = load_weekly(path)
    train, test = time_split(df, test_weeks=16)

    model_train = fit_model(train, FORMULA)
    test_pred = model_train.predict(test)
    base_pred = baseline_forecast(train, test)

    no_fest_model = fit_model(train, NO_FESTIVAL)
    ad_coef_no_fest = round(float(no_fest_model.params["ad_spend_k"]), 3)

    full_model = fit_model(df, FORMULA)
    pongal_fcst, pongal_low, pongal_high = what_if(
        full_model, week_no=107, festival=1, ad_spend_k=25, discount_pct=15
    )

    print(f"Train weeks: {len(train)}, Test weeks: {len(test)} (first test week: {test['week_start'].iloc[0].strftime('%Y-%m-%d')})")
    print(f"R-squared: {model_train.rsquared:.3f}")
    print(coef_table(model_train).to_string())
    print(f"Test MAE - model: {mae(test['orders'], test_pred):.1f}, baseline: {mae(test['orders'], base_pred):.1f}")
    print(f"Test MAPE - model: {mape(test['orders'], test_pred):.1f}%, baseline: {mape(test['orders'], base_pred):.1f}%")
    print(f"NO_FESTIVAL ad_spend_k coefficient: {ad_coef_no_fest:.3f}")
    print(f"Pongal 2026 forecast (week 107): {pongal_fcst} (95% PI: {pongal_low} to {pongal_high})")

    out_dir = Path("out")
    out_dir.mkdir(parents=True, exist_ok=True)
    _save_forecast_chart(df, train, test, test_pred, base_pred, out_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
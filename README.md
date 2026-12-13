# Nesavu Handlooms – Business Analytics & Forecasting

This repository contains my Trainee Data Scientist assessment project for **Nesavu Handlooms**, an online handloom business based in Erode. Using Python, SQLite, and statistical modeling, the project cleans messy 2025 order logs, evaluates an August checkout A/B experiment, and builds a weekly demand forecast for Pongal 2026.

## Project Structure

- `data/` — Raw input datasets (`orders.csv`, `experiment.csv`, `weekly_orders.csv`), kept untouched from the starter pack.
- `analysis.py` & `queries.sql` — Cleans order records, computes store KPIs, uncovers Simpson's paradox across courier zones, and runs 4 business SQL queries.
- `abtest.py` & `AB_TEST_MEMO.md` — Validates sample size and randomization, evaluates conversion and revenue impact of the one-page checkout, checks device segments with Bonferroni correction, and summarizes the rollout decision.
- `forecast.py` — Trains an OLS regression model on weekly order history, benchmarks it against an 8-week moving-average baseline, and forecasts Pongal 2026 demand.
- `stats_utils.py` — Statistics helper module (to be debugged and tested in Task 4).

## Setup & Installation

Run all commands from the root directory of this repository.

1. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Mac / Linux:
   source .venv/bin/activate
   ```

2. **Install the required packages:**
   ```bash
   pip install -r requirements.txt
   ```

## How to Run (Tasks 1–3)

| Command | Description | Generated Outputs |
| :--- | :--- | :--- |
| `python analysis.py` | Cleans 2025 orders, prints store KPIs, runs `queries.sql`, and checks late rates by courier and zone. | Console summary + `out/orders_clean.csv`, `out/monthly_revenue.png`, `out/late_by_courier.png` |
| `python abtest.py` | Runs SRM check, conversion z-test, Welch's revenue t-test, and Bonferroni-adjusted device breakdown. | Console A/B test results and device segment table |
| `python forecast.py` | Fits weekly OLS models, evaluates test MAE/MAPE against the baseline, and predicts Pongal 2026 orders. | Console model metrics & Pongal 2026 forecast + `out/forecast.png` |
# Retail Demand Forecast

Local forecasting project for a Streamlit-based demand planning demo in
Guayas.

## Overview

This project builds a complete local pipeline from raw retail time-series data
to a final forecasting app.

Final project outcome:

- final model: `xgb_tuned`
- selection basis: `validation`
- final app series: `Store 24 / SKU 115894`
- forecast window: `2014-01-01` to `2014-03-31`
- local tracking store: `mlruns/`

## Business Goal

The app answers one focused planning question:

> How many units of one selected item are expected to be sold on each day in
> Q1 2014 in a Guayas store?

The app is intentionally not a generic upload-and-infer tool. It is a compact
local demo for one finalized Guayas series.

## Final Model Decision

The final model was selected in
`notebooks/03_evaluation_deployment/09_evaluation_error_analysis.ipynb`
from the chapter-8 candidate runs logged in MLflow.

Selected model:

- `xgb_tuned`

Why this model:

- best `validation_mae`: `2.4451`
- best `validation_smape`: `1.0507`
- runner-up `xgb_baseline` is only marginally better on `validation_rmse`

Final validation metrics of `xgb_tuned`:

- `validation_mae`: `2.4451`
- `validation_rmse`: `6.5329`
- `validation_bias_mean_error`: `0.0895`
- `validation_pred_actual_ratio`: `1.0211`

The test split is intentionally kept out of model selection. The final model
decision is validation-based so the test period remains a separate holdout for
final, unbiased assessment if needed.

## Final App Scope

The final app was prepared in
`notebooks/03_evaluation_deployment/10_streamlit_readiness_deployment.ipynb`.

Final deployment scope:

- finalized series: `Store 24 / SKU 115894`
- horizon in app artifact: `90` days
- full coverage of `2014-01-01` to `2014-03-31`
- deployment artifact rows: `90`

Series-level app metrics:

- `MAE`: `5.5318`
- `RMSE`: `7.4603`
- `Bias`: `0.0033`
- `Pred/Actual Ratio`: `1.0002`

Selection rule for the final app series:

- full Q1 2014 coverage required
- at least `1000` total units in the target window
- ranking by calibration deviation plus `MAE`

## App Screenshot

![Local Streamlit app](screenshots/app_streamlit_final.png)

## Repository Structure

```text
notebooks/
  01_data_foundation/
  02_forecasting_modeling/
  03_evaluation_deployment/
app/
data/
model/
artifacts/
mlruns/
docs/
screenshots/
```

Important locations:

- `app/main.py`: Streamlit UI
- `app/config.py`: app configuration and artifact paths
- `data/data_utils.py`: app data loading and filtering
- `model/model_utils.py`: model and metrics loading
- `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/`:
  final app artifacts
- `docs/project_overview.md`: concise project context

## Run Locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the app directly:

```bash
streamlit run app/main.py
```

## GitHub Usage Notes

A fresh GitHub clone needs two types of files:

1. tracked source files from this repository
2. external/local data or final app artifacts

The raw dataset is not committed because `train.csv` is several GB large. The
data source is the Kaggle competition
[`Corporacion Favorita Grocery Sales Forecasting`](https://www.kaggle.com/competitions/favorita-grocery-sales-forecasting/data).

Before reproducing the full notebook pipeline, download the competition data
from Kaggle and place these files under `data/raw/`:

- `holidays_events.csv`
- `items.csv`
- `oil.csv`
- `stores.csv`
- `train.csv`
- `transactions.csv`

For running only the final Streamlit app, the required small final app
artifacts are:

- `artifacts/03_evaluation_deployment/09_evaluation_error_analysis/eval_summary.json`
- `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/app_forecast_frame.parquet`
- `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/app_metrics_summary.json`
- `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/final_model_bundle.joblib`
- `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/open_decisions_for_app.json`

The repository `.gitignore` keeps large raw, intermediate and MLflow files out
of Git, but explicitly allows the small final app artifacts above so the app
can be made runnable from GitHub without committing the full dataset.

## Reproduce The Pipeline

If the local artifacts are not available, execute the notebooks in order:

1. `notebooks/01_data_foundation/01_setup_import.ipynb`
2. `notebooks/01_data_foundation/02_scope_filtering.ipynb`
3. `notebooks/01_data_foundation/03_eda.ipynb`
4. `notebooks/01_data_foundation/04_data_preparation.ipynb`
5. `notebooks/02_forecasting_modeling/05_feature_engineering.ipynb`
6. `notebooks/02_forecasting_modeling/06_modeling_basis_split.ipynb`
7. `notebooks/02_forecasting_modeling/07_baselines_classical_ts.ipynb`
8. `notebooks/02_forecasting_modeling/08_ml_forecasting_model.ipynb`
9. `notebooks/03_evaluation_deployment/09_evaluation_error_analysis.ipynb`
10. `notebooks/03_evaluation_deployment/10_streamlit_readiness_deployment.ipynb`

Key final artifacts:

- `artifacts/03_evaluation_deployment/09_evaluation_error_analysis/eval_summary.json`
- `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/app_forecast_frame.parquet`
- `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/app_metrics_summary.json`
- `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/final_model_bundle.joblib`

## MLflow

The local MLflow store is:

```text
mlruns/
```

The final selected run is:

- run id: `8d6d14626c1e4b89a56b14de744828bd`
- run name: `xgb_tuned`

## Limitations

- the app is intentionally scoped to one finalized series, not a general
  multi-series production frontend
- model selection is validation-based so the test split remains a separate
  holdout and is not used for candidate selection
- no further retraining cycle is planned in this submission state

## Documentation

- `docs/project_overview.md`

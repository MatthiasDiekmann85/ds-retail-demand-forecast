from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
WORKLOAD_DIR = ROOT_DIR / "Workload"
NOTEBOOKS_DIR = ROOT_DIR / "notebooks"
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
MLFLOW_RUNS_DIR = ROOT_DIR / "mlruns"

DATA_FOUNDATION_ARTIFACTS = ARTIFACTS_DIR / "01_data_foundation"
MODELING_ARTIFACTS = ARTIFACTS_DIR / "02_forecasting_modeling"
DEPLOYMENT_ARTIFACTS = ARTIFACTS_DIR / "03_evaluation_deployment"

APP_DATA_PATH = DEPLOYMENT_ARTIFACTS / "10_streamlit_readiness_deployment" / "app_forecast_frame.parquet"
APP_METRICS_PATH = DEPLOYMENT_ARTIFACTS / "10_streamlit_readiness_deployment" / "app_metrics_summary.json"
OPEN_DECISIONS_PATH = DEPLOYMENT_ARTIFACTS / "10_streamlit_readiness_deployment" / "open_decisions_for_app.json"
MODEL_BUNDLE_PATH = DEPLOYMENT_ARTIFACTS / "10_streamlit_readiness_deployment" / "final_model_bundle.joblib"

APP_TITLE = "Retail Demand Forecast"
APP_SUBTITLE = "Demand Planning Demo for Guayas"
FORECAST_WINDOW_START = "2014-01-01"
FORECAST_WINDOW_END = "2014-03-31"
ALLOWED_HORIZONS = (7, 14, 28, 90)

DEFAULT_SERIES = {"store_nbr": 24, "item_nbr": 115894}

# Die finale Abgabe-App ist bewusst auf genau eine gepruefte Serie zugeschnitten.
PREFERRED_SERIES_CANDIDATES = (
    {"store_nbr": 24, "item_nbr": 115894},
)

OPEN_DECISIONS = {
    "target_series_finalized": True,
    "jan_to_mar_2014_fully_covered": True,
    "official_submission_model_fixed": True,
    "best_model_confirmed_by_validation_only": True,
    "test_set_still_unconsumed": False,
}

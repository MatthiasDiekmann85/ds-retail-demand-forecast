from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from model.forecast_experiments import (
    EXPERIMENT_NAME,
    build_experiment_plan_frame,
    build_comparison_summary,
    build_param_overview_frame,
    comparison_to_frame,
    configure_mlflow,
    load_chapter8_model_configs,
    load_split_artifacts,
    run_validation_experiment_from_config,
)


SPLIT_DIR = ROOT_DIR / "artifacts" / "02_forecasting_modeling" / "06_modeling_basis_split" / "splits"
MODEL_DIR = ROOT_DIR / "artifacts" / "02_forecasting_modeling" / "08_ml_forecasting_model"


def main() -> None:
    mlflow_config = configure_mlflow(ROOT_DIR)
    artifacts = load_split_artifacts(SPLIT_DIR, include_test=False)
    model_configs = load_chapter8_model_configs(ROOT_DIR)
    experiment_plan = build_experiment_plan_frame(model_configs)
    param_overview = build_param_overview_frame(model_configs)

    experiment_results = [
        run_validation_experiment_from_config(
            root_dir=ROOT_DIR,
            df_train_model=artifacts["df_train"],
            df_valid_model=artifacts["df_valid"],
            split_meta=artifacts["split_meta"],
            config=config,
        )
        for config in model_configs
    ]

    comparison = build_comparison_summary(experiment_results)
    comparison_frame = comparison_to_frame(comparison)

    experiment_plan_path = MODEL_DIR / "experiment_plan_model_candidates.csv"
    param_overview_path = MODEL_DIR / "param_overview_model_candidates.csv"
    comparison_json_path = MODEL_DIR / "validation_comparison_model_candidates.json"
    comparison_csv_path = MODEL_DIR / "validation_comparison_model_candidates.csv"
    experiment_plan.to_csv(experiment_plan_path, index=False)
    param_overview.to_csv(param_overview_path, index=False)
    comparison_json_path.write_text(json.dumps(comparison, indent=2), encoding="utf-8")
    comparison_frame.to_csv(comparison_csv_path, index=False)

    print("MLflow tracking URI:", mlflow_config["tracking_uri"])
    print("MLflow tracking dir:", mlflow_config["tracking_dir"])
    print("MLflow experiment:", EXPERIMENT_NAME)
    print("Saved comparison artifacts:")
    print(experiment_plan_path)
    print(param_overview_path)
    print(comparison_json_path)
    print(comparison_csv_path)
    print(comparison_frame.to_string(index=False))


if __name__ == "__main__":
    main()

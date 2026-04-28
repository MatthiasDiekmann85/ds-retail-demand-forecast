from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd


def load_model_bundle(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Model bundle not found: {path}")
    return joblib.load(path)


def to_unit_sales(values: np.ndarray) -> np.ndarray:
    result = np.asarray(values, dtype=float)
    return np.clip(result, a_min=0, a_max=None)


def predict_frame(input_df: pd.DataFrame, bundle: dict) -> pd.DataFrame:
    feature_cols = bundle["feature_cols_model"]
    missing = [col for col in feature_cols if col not in input_df.columns]
    if missing:
        raise ValueError(f"Missing feature columns for inference: {missing}")

    pipeline = bundle["pipeline"]
    predictions = pipeline.predict(input_df[feature_cols])
    predictions = to_unit_sales(predictions)

    result = input_df.copy()
    result["y_pred"] = predictions
    return result


def load_metrics_summary(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))

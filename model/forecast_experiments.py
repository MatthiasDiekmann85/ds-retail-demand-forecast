from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import mlflow
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBRegressor

EXPERIMENT_NAME = "favorita_time_series_forecasting"
DEFAULT_MODEL_CONFIG_PATH = Path("model") / "chapter8_model_configs.json"

XGB_BASE_PARAMS = {
    "n_estimators": 100,
    "max_depth": 5,
    "learning_rate": 0.1,
    "subsample": 1.0,
    "colsample_bytree": 1.0,
    "reg_lambda": 1.0,
    "objective": "reg:squarederror",
    "tree_method": "hist",
    "n_jobs": -1,
    "random_state": 42,
}

XGB_TUNED_PARAMS = {
    "n_estimators": 300,
    "max_depth": 6,
    "learning_rate": 0.05,
    "subsample": 0.8,
    "colsample_bytree": 0.8,
    "reg_lambda": 2.0,
    "reg_alpha": 0.1,
    "min_child_weight": 5,
    "objective": "reg:squarederror",
    "tree_method": "hist",
    "n_jobs": -1,
    "random_state": 42,
}

LSTM_BASE_PARAMS = {
    "lookback": 28,
    "top_n_series": 50,
    "max_train_windows": 50000,
    "max_valid_windows": 10000,
    "epochs": 5,
    "batch_size": 256,
    "units": 32,
    "dropout": 0.1,
    "learning_rate": 0.001,
    "random_state": 42,
}


def load_chapter8_model_configs(
    root_dir: Path,
    config_path: Path | None = None,
) -> list[dict[str, Any]]:
    resolved_path = config_path or (root_dir / DEFAULT_MODEL_CONFIG_PATH)
    configs = json.loads(resolved_path.read_text(encoding="utf-8"))
    if not isinstance(configs, list) or not configs:
        raise ValueError("Die Modellkonfiguration fuer Kapitel 8 muss eine nicht-leere JSON-Liste sein.")

    required_keys = {"run_name", "model_type", "params"}
    normalized: list[dict[str, Any]] = []
    for raw_config in configs:
        if not isinstance(raw_config, dict):
            raise ValueError("Jeder JSON-Eintrag fuer Kapitel 8 muss ein Objekt sein.")
        missing_keys = required_keys - set(raw_config)
        if missing_keys:
            missing = ", ".join(sorted(missing_keys))
            raise ValueError(f"Fehlende Schluessel in Kapitel-8-Konfiguration: {missing}")

        config = dict(raw_config)
        config.setdefault("artifact_suffix", config["run_name"])
        config.setdefault("scope", "global_all_series")
        config.setdefault("status", "implemented")
        config.setdefault("reason", "")
        normalized.append(config)

    return normalized


def build_experiment_plan_frame(model_configs: list[dict[str, Any]]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "run_name": config["run_name"],
                "model_type": config["model_type"],
                "scope": config.get("scope", ""),
                "status": config.get("status", ""),
                "reason": config.get("reason", ""),
            }
            for config in model_configs
        ]
    )


def build_param_overview_frame(model_configs: list[dict[str, Any]]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for config in model_configs:
        row = {
            "run_name": config["run_name"],
            "model_type": config["model_type"],
        }
        row.update(config["params"])
        rows.append(row)
    return pd.DataFrame(rows)


def configure_mlflow(root_dir: Path) -> dict[str, Path | str]:
    tracking_dir = root_dir / "mlruns"
    tracking_dir.mkdir(parents=True, exist_ok=True)

    tracking_uri = tracking_dir.resolve().as_uri()
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(EXPERIMENT_NAME)

    return {
        "tracking_uri": tracking_uri,
        "tracking_dir": tracking_dir,
    }


def load_split_artifacts(split_dir: Path, include_test: bool = False) -> dict[str, Any]:
    artifacts: dict[str, Any] = {
        "df_train": pd.read_parquet(split_dir / "train.parquet"),
        "df_valid": pd.read_parquet(split_dir / "valid.parquet"),
        "split_meta": json.loads((split_dir / "split_meta.json").read_text(encoding="utf-8")),
    }
    if include_test:
        artifacts["df_test"] = pd.read_parquet(split_dir / "test.parquet")
    return artifacts


def build_preprocessor(
    numeric_features: list[str],
    categorical_features: list[str],
) -> tuple[ColumnTransformer, list[str], list[str]]:
    force_categorical = [c for c in ["class", "cluster"] if c in numeric_features]
    numeric_features_model = [c for c in numeric_features if c not in force_categorical]
    categorical_features_model = list(dict.fromkeys(categorical_features + force_categorical))

    numeric_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
        ]
    )
    categorical_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_pipe, numeric_features_model),
            ("cat", categorical_pipe, categorical_features_model),
        ],
        remainder="drop",
    )
    return preprocessor, numeric_features_model, categorical_features_model


def build_xgb(params: dict[str, Any]) -> XGBRegressor:
    return XGBRegressor(**params)


def to_unit_sales(values: np.ndarray) -> np.ndarray:
    result = np.asarray(values, dtype=np.float64)
    return np.clip(result, a_min=0, a_max=None)


def smape(actual: np.ndarray, predicted: np.ndarray) -> float:
    actual = np.asarray(actual, dtype=np.float64)
    predicted = np.asarray(predicted, dtype=np.float64)
    denominator = np.abs(actual) + np.abs(predicted)
    valid = denominator > 0
    if not np.any(valid):
        return 0.0
    return float(np.mean(2.0 * np.abs(predicted[valid] - actual[valid]) / denominator[valid]))


def compute_validation_summary(pred_df: pd.DataFrame, target_col: str) -> dict[str, float]:
    actual = pred_df[target_col].to_numpy(dtype=np.float64)
    predicted = pred_df["y_pred"].to_numpy(dtype=np.float64)
    actual_sum = actual.sum()
    pred_actual_ratio = float(predicted.sum() / actual_sum) if actual_sum != 0 else np.nan

    return {
        "validation_mae": float(mean_absolute_error(actual, predicted)),
        "validation_rmse": float(np.sqrt(mean_squared_error(actual, predicted))),
        "validation_bias_mean_error": float((predicted - actual).mean()),
        "validation_smape": smape(actual, predicted),
        "validation_pred_actual_ratio": pred_actual_ratio,
        "validation_underforecast_pct": (
            float(1.0 - pred_actual_ratio) if not np.isnan(pred_actual_ratio) else np.nan
        ),
    }


def _prepare_feature_frame(
    frame: pd.DataFrame,
    feature_cols: list[str],
    categorical_features_model: list[str],
) -> pd.DataFrame:
    feature_frame = frame[feature_cols].copy()
    for col in categorical_features_model:
        feature_frame[col] = feature_frame[col].astype("string")
    return feature_frame


def _feature_importance_frame(
    pipeline: Pipeline,
    numeric_features_model: list[str],
    categorical_features_model: list[str],
) -> pd.DataFrame:
    cat_feature_names: list[str] = []
    if categorical_features_model:
        one_hot = (
            pipeline.named_steps["preprocessor"]
            .named_transformers_["cat"]
            .named_steps["onehot"]
        )
        cat_feature_names = list(one_hot.get_feature_names_out(categorical_features_model))

    transformed_feature_names = numeric_features_model + cat_feature_names
    return (
        pd.DataFrame(
            {
                "feature": transformed_feature_names,
                "importance": pipeline.named_steps["model"].feature_importances_,
            }
        )
        .sort_values("importance", ascending=False)
        .reset_index(drop=True)
    )


def _log_validation_run(
    run_name: str,
    model_type: str,
    model_label: str,
    split_meta: dict[str, Any],
    params: dict[str, Any],
    feature_cols: list[str],
    numeric_features_model: list[str],
    categorical_features_model: list[str],
    validation_summary: dict[str, float],
    artifact_paths: dict[str, Path],
) -> str:
    with mlflow.start_run(run_name=run_name) as run:
        mlflow.log_param("model_type", model_type)
        mlflow.log_param("model_label", model_label)
        mlflow.log_param("target_col", split_meta["target_col_raw"])
        mlflow.log_param("target_scale", "unit_sales")
        mlflow.log_param("selection_split", "validation")
        mlflow.log_param("test_split_used", False)
        mlflow.log_param("n_features", len(feature_cols))
        mlflow.log_param("n_numeric_features", len(numeric_features_model))
        mlflow.log_param("n_categorical_features", len(categorical_features_model))
        mlflow.log_param("valid_start", split_meta["valid_start"])
        mlflow.log_param("test_start", split_meta["test_start"])
        for key, value in params.items():
            mlflow.log_param(key, value)

        for key, value in validation_summary.items():
            if not pd.isna(value):
                mlflow.log_metric(key, float(value))

        for artifact_name, artifact_path in artifact_paths.items():
            if artifact_path.exists():
                mlflow.log_artifact(str(artifact_path), artifact_path=artifact_name)

        return run.info.run_id


def run_xgb_validation_experiment(
    root_dir: Path,
    df_train_model: pd.DataFrame,
    df_valid_model: pd.DataFrame,
    split_meta: dict[str, Any],
    run_name: str,
    artifact_suffix: str,
    xgb_params: dict[str, Any],
) -> dict[str, Any]:
    model_dir = root_dir / "artifacts" / "02_forecasting_modeling" / "08_ml_forecasting_model"
    model_dir.mkdir(parents=True, exist_ok=True)

    feature_cols = split_meta["feature_cols_model"]
    numeric_features = split_meta["numeric_features"]
    categorical_features = split_meta["categorical_features"]
    target_col = split_meta["target_col_raw"]

    preprocessor, numeric_features_model, categorical_features_model = build_preprocessor(
        numeric_features,
        categorical_features,
    )

    X_train = _prepare_feature_frame(df_train_model, feature_cols, categorical_features_model)
    X_valid = _prepare_feature_frame(df_valid_model, feature_cols, categorical_features_model)
    y_train = df_train_model[target_col].copy()

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", build_xgb(xgb_params)),
        ]
    )
    pipeline.fit(X_train, y_train)

    valid_pred = to_unit_sales(pipeline.predict(X_valid))
    pred_valid_df = df_valid_model[["date", "store_nbr", "item_nbr", target_col]].copy()
    pred_valid_df["y_pred"] = valid_pred
    pred_valid_df["error"] = pred_valid_df["y_pred"] - pred_valid_df[target_col]
    pred_valid_df["abs_error"] = pred_valid_df["error"].abs()

    validation_summary = compute_validation_summary(pred_valid_df, target_col)
    metrics_export = pd.DataFrame(
        [
            {
                "model": artifact_suffix,
                "split": "valid",
                "MAE": validation_summary["validation_mae"],
                "RMSE": validation_summary["validation_rmse"],
                "Bias_Mean_Error": validation_summary["validation_bias_mean_error"],
                "sMAPE": validation_summary["validation_smape"],
                "Pred_Actual_Ratio": validation_summary["validation_pred_actual_ratio"],
                "Underforecast_Pct": validation_summary["validation_underforecast_pct"],
            }
        ]
    )

    model_bundle = {
        "pipeline": pipeline,
        "feature_cols_model": feature_cols,
        "numeric_features_model": numeric_features_model,
        "categorical_features_model": categorical_features_model,
        "target_col": target_col,
        "target_scale": "unit_sales",
        "model_type": "XGBRegressor",
        "params": xgb_params,
        "trained_on": "train",
        "selection_split": "validation",
    }

    model_path = model_dir / f"model_bundle_{artifact_suffix}.joblib"
    pred_path = model_dir / f"validation_predictions_{artifact_suffix}.parquet"
    metrics_path = model_dir / f"validation_metrics_{artifact_suffix}.csv"
    summary_path = model_dir / f"validation_summary_{artifact_suffix}.json"

    joblib.dump(model_bundle, model_path)
    pred_valid_df.to_parquet(pred_path, index=False)
    metrics_export.to_csv(metrics_path, index=False)
    summary_path.write_text(json.dumps(validation_summary, indent=2), encoding="utf-8")

    feature_importance = _feature_importance_frame(
        pipeline,
        numeric_features_model,
        categorical_features_model,
    )

    artifact_paths = {
        "model_bundle": model_path,
        "validation_predictions": pred_path,
        "validation_metrics": metrics_path,
        "validation_summary": summary_path,
    }
    run_id = _log_validation_run(
        run_name=run_name,
        model_type="XGBRegressor",
        model_label=artifact_suffix,
        split_meta=split_meta,
        params=xgb_params,
        feature_cols=feature_cols,
        numeric_features_model=numeric_features_model,
        categorical_features_model=categorical_features_model,
        validation_summary=validation_summary,
        artifact_paths=artifact_paths,
    )

    return {
        "run_id": run_id,
        "model_label": artifact_suffix,
        "model_type": "XGBRegressor",
        "scope": "global_all_series",
        "params": xgb_params,
        "validation_summary": validation_summary,
        "metrics_export": metrics_export,
        "feature_importance": feature_importance,
        "model_path": model_path,
        "pred_path": pred_path,
        "metrics_path": metrics_path,
        "summary_path": summary_path,
    }


def _select_top_series(
    df_train_model: pd.DataFrame,
    target_col: str,
    top_n_series: int,
) -> pd.DataFrame:
    return (
        df_train_model.groupby(["store_nbr", "item_nbr"], as_index=False)[target_col]
        .sum()
        .sort_values(target_col, ascending=False)
        .head(top_n_series)[["store_nbr", "item_nbr"]]
    )


def _filter_to_series(frame: pd.DataFrame, series_keys: pd.DataFrame) -> pd.DataFrame:
    return frame.merge(series_keys, on=["store_nbr", "item_nbr"], how="inner")


def _encode_lstm_features(
    df_train: pd.DataFrame,
    df_valid: pd.DataFrame,
    feature_cols: list[str],
    categorical_features: list[str],
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    categorical_set = set(categorical_features)
    train_features = pd.DataFrame(index=df_train.index)
    valid_features = pd.DataFrame(index=df_valid.index)
    encoders: dict[str, dict[str, int]] = {}
    numeric_medians: dict[str, float] = {}

    for col in feature_cols:
        if col in categorical_set or df_train[col].dtype.name in {"object", "category", "string"}:
            train_values = df_train[col].astype("string").fillna("__missing__")
            valid_values = df_valid[col].astype("string").fillna("__missing__")
            categories = pd.Index(train_values.unique())
            mapping = {value: idx for idx, value in enumerate(categories)}
            encoders[col] = mapping
            train_features[col] = train_values.map(mapping).fillna(-1).astype("float32")
            valid_features[col] = valid_values.map(mapping).fillna(-1).astype("float32")
        else:
            train_values = pd.to_numeric(df_train[col], errors="coerce")
            valid_values = pd.to_numeric(df_valid[col], errors="coerce")
            median = float(train_values.median()) if not train_values.dropna().empty else 0.0
            numeric_medians[col] = median
            train_features[col] = train_values.fillna(median).astype("float32")
            valid_features[col] = valid_values.fillna(median).astype("float32")

    scaler = StandardScaler()
    train_scaled = pd.DataFrame(
        scaler.fit_transform(train_features),
        columns=feature_cols,
        index=df_train.index,
    ).astype("float32")
    valid_scaled = pd.DataFrame(
        scaler.transform(valid_features),
        columns=feature_cols,
        index=df_valid.index,
    ).astype("float32")

    metadata = {
        "feature_cols": feature_cols,
        "categorical_encoders": encoders,
        "numeric_medians": numeric_medians,
        "scaler": scaler,
    }
    return train_scaled, valid_scaled, metadata


def _build_lstm_windows(
    feature_frame: pd.DataFrame,
    meta_frame: pd.DataFrame,
    target_col: str,
    lookback: int,
    valid_only: bool,
    max_windows: int | None,
    random_state: int,
) -> tuple[np.ndarray, np.ndarray, pd.DataFrame]:
    x_windows: list[np.ndarray] = []
    y_values: list[float] = []
    prediction_rows: list[dict[str, Any]] = []

    working = meta_frame[["date", "store_nbr", "item_nbr", target_col, "is_valid_row"]].copy()
    working = working.join(feature_frame)
    working = working.sort_values(["store_nbr", "item_nbr", "date"])

    feature_cols = list(feature_frame.columns)
    for _, group in working.groupby(["store_nbr", "item_nbr"], sort=False):
        values = group[feature_cols].to_numpy(dtype=np.float32)
        target = group[target_col].to_numpy(dtype=np.float32)
        is_valid = group["is_valid_row"].to_numpy(dtype=bool)
        row_meta = group[["date", "store_nbr", "item_nbr", target_col]].reset_index(drop=True)

        for idx in range(lookback, len(group)):
            if valid_only and not is_valid[idx]:
                continue
            if not valid_only and is_valid[idx]:
                continue
            x_windows.append(values[idx - lookback : idx])
            y_values.append(float(target[idx]))
            prediction_rows.append(row_meta.iloc[idx].to_dict())

    if not x_windows:
        raise ValueError("Keine LSTM-Sequenzen erzeugt. Pruefe lookback und Serienauswahl.")

    if max_windows is not None and len(x_windows) > max_windows:
        rng = np.random.default_rng(random_state)
        selected = np.sort(rng.choice(len(x_windows), size=max_windows, replace=False))
        x_windows = [x_windows[idx] for idx in selected]
        y_values = [y_values[idx] for idx in selected]
        prediction_rows = [prediction_rows[idx] for idx in selected]

    return (
        np.stack(x_windows).astype("float32"),
        np.asarray(y_values, dtype=np.float32),
        pd.DataFrame(prediction_rows),
    )


def run_lstm_validation_experiment(
    root_dir: Path,
    df_train_model: pd.DataFrame,
    df_valid_model: pd.DataFrame,
    split_meta: dict[str, Any],
    run_name: str = "lstm_baseline",
    artifact_suffix: str = "lstm_baseline",
    lstm_params: dict[str, Any] | None = None,
) -> dict[str, Any]:
    try:
        import tensorflow as tf
        from tensorflow.keras import Sequential
        from tensorflow.keras.layers import Dense, Dropout, Input, LSTM
        from tensorflow.keras.optimizers import Adam
    except ImportError as exc:
        raise ImportError(
            "TensorFlow/Keras ist fuer lstm_baseline erforderlich. "
            "Installiere zuerst die Projekt-Dependencies aus requirements.txt."
        ) from exc

    model_dir = root_dir / "artifacts" / "02_forecasting_modeling" / "08_ml_forecasting_model"
    model_dir.mkdir(parents=True, exist_ok=True)

    params = dict(LSTM_BASE_PARAMS)
    if lstm_params:
        params.update(lstm_params)

    random_state = int(params["random_state"])
    tf.keras.utils.set_random_seed(random_state)

    feature_cols = split_meta["feature_cols_model"]
    categorical_features = split_meta["categorical_features"]
    target_col = split_meta["target_col_raw"]

    series_keys = _select_top_series(
        df_train_model,
        target_col=target_col,
        top_n_series=int(params["top_n_series"]),
    )
    df_train_small = _filter_to_series(df_train_model, series_keys).copy()
    df_valid_small = _filter_to_series(df_valid_model, series_keys).copy()

    train_features, valid_features, preprocessing_metadata = _encode_lstm_features(
        df_train_small,
        df_valid_small,
        feature_cols,
        categorical_features,
    )

    train_features = train_features.reset_index(drop=True)
    valid_features = valid_features.reset_index(drop=True)

    train_meta = df_train_small[["date", "store_nbr", "item_nbr", target_col]].reset_index(drop=True)
    train_meta["is_valid_row"] = False
    valid_meta = df_valid_small[["date", "store_nbr", "item_nbr", target_col]].reset_index(drop=True)
    valid_meta["is_valid_row"] = True

    combined_features = pd.concat([train_features, valid_features], axis=0, ignore_index=True)
    combined_meta = pd.concat([train_meta, valid_meta], axis=0, ignore_index=True)

    X_train, y_train, _ = _build_lstm_windows(
        feature_frame=combined_features,
        meta_frame=combined_meta,
        target_col=target_col,
        lookback=int(params["lookback"]),
        valid_only=False,
        max_windows=int(params["max_train_windows"]),
        random_state=random_state,
    )
    X_valid, y_valid, pred_valid_df = _build_lstm_windows(
        feature_frame=combined_features,
        meta_frame=combined_meta,
        target_col=target_col,
        lookback=int(params["lookback"]),
        valid_only=True,
        max_windows=int(params["max_valid_windows"]),
        random_state=random_state,
    )

    model = Sequential(
        [
            Input(shape=(X_train.shape[1], X_train.shape[2])),
            LSTM(int(params["units"])),
            Dropout(float(params["dropout"])),
            Dense(1),
        ]
    )
    model.compile(
        optimizer=Adam(learning_rate=float(params["learning_rate"])),
        loss="mae",
    )
    history = model.fit(
        X_train,
        y_train,
        validation_data=(X_valid, y_valid),
        epochs=int(params["epochs"]),
        batch_size=int(params["batch_size"]),
        verbose=0,
    )

    valid_pred = to_unit_sales(model.predict(X_valid, verbose=0).reshape(-1))
    pred_valid_df = pred_valid_df.copy()
    pred_valid_df["y_pred"] = valid_pred
    pred_valid_df["error"] = pred_valid_df["y_pred"] - pred_valid_df[target_col]
    pred_valid_df["abs_error"] = pred_valid_df["error"].abs()

    validation_summary = compute_validation_summary(pred_valid_df, target_col)
    metrics_export = pd.DataFrame(
        [
            {
                "model": artifact_suffix,
                "split": "valid",
                "MAE": validation_summary["validation_mae"],
                "RMSE": validation_summary["validation_rmse"],
                "Bias_Mean_Error": validation_summary["validation_bias_mean_error"],
                "sMAPE": validation_summary["validation_smape"],
                "Pred_Actual_Ratio": validation_summary["validation_pred_actual_ratio"],
                "Underforecast_Pct": validation_summary["validation_underforecast_pct"],
            }
        ]
    )

    keras_model_path = model_dir / f"keras_model_{artifact_suffix}.keras"
    bundle_path = model_dir / f"model_bundle_{artifact_suffix}.joblib"
    pred_path = model_dir / f"validation_predictions_{artifact_suffix}.parquet"
    metrics_path = model_dir / f"validation_metrics_{artifact_suffix}.csv"
    summary_path = model_dir / f"validation_summary_{artifact_suffix}.json"
    history_path = model_dir / f"training_history_{artifact_suffix}.json"

    model.save(keras_model_path)
    joblib.dump(
        {
            "keras_model_path": str(keras_model_path),
            "preprocessing_metadata": preprocessing_metadata,
            "series_keys": series_keys,
            "target_col": target_col,
            "target_scale": "unit_sales",
            "model_type": "LSTM",
            "params": params,
            "trained_on": "train",
            "selection_split": "validation",
        },
        bundle_path,
    )
    pred_valid_df.to_parquet(pred_path, index=False)
    metrics_export.to_csv(metrics_path, index=False)
    summary_path.write_text(json.dumps(validation_summary, indent=2), encoding="utf-8")
    history_path.write_text(json.dumps(history.history, indent=2), encoding="utf-8")

    artifact_paths = {
        "keras_model": keras_model_path,
        "model_bundle": bundle_path,
        "validation_predictions": pred_path,
        "validation_metrics": metrics_path,
        "validation_summary": summary_path,
        "training_history": history_path,
    }
    run_id = _log_validation_run(
        run_name=run_name,
        model_type="LSTM",
        model_label=artifact_suffix,
        split_meta=split_meta,
        params=params,
        feature_cols=feature_cols,
        numeric_features_model=feature_cols,
        categorical_features_model=[],
        validation_summary=validation_summary,
        artifact_paths=artifact_paths,
    )

    return {
        "run_id": run_id,
        "model_label": artifact_suffix,
        "model_type": "LSTM",
        "scope": "sampled_top_series_sequence_model",
        "params": params,
        "validation_summary": validation_summary,
        "metrics_export": metrics_export,
        "feature_importance": pd.DataFrame(),
        "model_path": bundle_path,
        "keras_model_path": keras_model_path,
        "pred_path": pred_path,
        "metrics_path": metrics_path,
        "summary_path": summary_path,
        "history_path": history_path,
    }


def run_validation_experiment_from_config(
    root_dir: Path,
    df_train_model: pd.DataFrame,
    df_valid_model: pd.DataFrame,
    split_meta: dict[str, Any],
    config: dict[str, Any],
) -> dict[str, Any]:
    model_type = str(config["model_type"]).lower()
    run_name = str(config["run_name"])
    artifact_suffix = str(config.get("artifact_suffix", run_name))
    params = dict(config["params"])

    if model_type == "xgboost":
        result = run_xgb_validation_experiment(
            root_dir=root_dir,
            df_train_model=df_train_model,
            df_valid_model=df_valid_model,
            split_meta=split_meta,
            run_name=run_name,
            artifact_suffix=artifact_suffix,
            xgb_params=params,
        )
    elif model_type == "lstm":
        result = run_lstm_validation_experiment(
            root_dir=root_dir,
            df_train_model=df_train_model,
            df_valid_model=df_valid_model,
            split_meta=split_meta,
            run_name=run_name,
            artifact_suffix=artifact_suffix,
            lstm_params=params,
        )
    else:
        raise ValueError(
            f"Nicht unterstuetzter model_type '{config['model_type']}' in Kapitel-8-Konfiguration."
        )

    result["config_model_type"] = config["model_type"]
    result["config_scope"] = config.get("scope")
    result["config_reason"] = config.get("reason")
    return result


def build_comparison_summary(results: list[dict[str, Any]]) -> dict[str, Any]:
    experiments = []
    for result in results:
        summary = result["validation_summary"]
        experiments.append(
            {
                "model_label": result["model_label"],
                "model_type": result["model_type"],
                "scope": result["scope"],
                "validation_mae": summary["validation_mae"],
                "validation_rmse": summary["validation_rmse"],
                "validation_bias_mean_error": summary["validation_bias_mean_error"],
                "validation_smape": summary["validation_smape"],
                "validation_pred_actual_ratio": summary["validation_pred_actual_ratio"],
                "validation_underforecast_pct": summary["validation_underforecast_pct"],
                "run_id": result["run_id"],
            }
        )
    return {"experiments": experiments}


def comparison_to_frame(comparison: dict[str, Any]) -> pd.DataFrame:
    return pd.DataFrame(comparison["experiments"]).sort_values(
        ["validation_mae", "validation_rmse"],
        ascending=True,
    )

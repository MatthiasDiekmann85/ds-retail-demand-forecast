from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

import pandas as pd


REQUIRED_APP_COLUMNS = {"date", "store_nbr", "item_nbr", "y_pred"}
OPTIONAL_COLUMNS = ("unit_sales", "forecast_horizon_days", "y_pred_raw", "calibration_factor")


def load_app_forecast_frame(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()

    if path.suffix == ".parquet":
        frame = pd.read_parquet(path)
    elif path.suffix == ".csv":
        frame = pd.read_csv(path)
    elif path.suffix == ".json":
        frame = pd.DataFrame(json.loads(path.read_text(encoding="utf-8")))
    else:
        raise ValueError(f"Unsupported app artifact format: {path.suffix}")

    missing = REQUIRED_APP_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"App artifact missing required columns: {sorted(missing)}")

    frame = frame.copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    frame = frame.dropna(subset=["date"])
    return frame.sort_values(["store_nbr", "item_nbr", "date"]).reset_index(drop=True)


def list_available_series(frame: pd.DataFrame) -> list[dict[str, int]]:
    if frame.empty:
        return []
    return [
        {"store_nbr": int(row.store_nbr), "item_nbr": int(row.item_nbr)}
        for row in frame[["store_nbr", "item_nbr"]]
        .drop_duplicates()
        .sort_values(["store_nbr", "item_nbr"])
        .itertuples(index=False)
    ]


def resolve_default_series(
    frame: pd.DataFrame, preferred_candidates: Iterable[dict[str, int]]
) -> dict[str, int] | None:
    available = {
        (int(row.store_nbr), int(row.item_nbr))
        for row in frame[["store_nbr", "item_nbr"]].drop_duplicates().itertuples(index=False)
    }
    for candidate in preferred_candidates:
        key = (candidate["store_nbr"], candidate["item_nbr"])
        if key in available:
            return dict(candidate)
    if not available:
        return None
    store_nbr, item_nbr = sorted(available)[0]
    return {"store_nbr": store_nbr, "item_nbr": item_nbr}


def format_series_label(series: dict[str, int]) -> str:
    return f"Store {series['store_nbr']} / SKU {series['item_nbr']}"


def filter_frame_for_window(frame: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    start_ts = pd.Timestamp(start)
    end_ts = pd.Timestamp(end)
    mask = frame["date"].between(start_ts, end_ts)
    return frame.loc[mask].copy()


def filter_frame_for_horizon(
    frame: pd.DataFrame, series: dict[str, int], horizon_days: int
) -> pd.DataFrame:
    subset = frame[
        (frame["store_nbr"] == series["store_nbr"])
        & (frame["item_nbr"] == series["item_nbr"])
    ].copy()
    if subset.empty:
        return subset

    if "forecast_horizon_days" in subset.columns:
        return subset.loc[subset["forecast_horizon_days"] <= horizon_days].copy()

    start_date = subset["date"].min()
    end_date = start_date + pd.Timedelta(days=horizon_days - 1)
    return subset.loc[subset["date"] <= end_date].copy()


def build_plot_frame(frame: pd.DataFrame) -> pd.DataFrame:
    value_cols = ["y_pred"]
    if "unit_sales" in frame.columns:
        value_cols.insert(0, "unit_sales")
    plot_frame = frame[["date", *value_cols]].copy()
    return (
        plot_frame.groupby("date", as_index=False)[value_cols]
        .sum()
        .sort_values("date")
        .rename(columns={"unit_sales": "actual", "y_pred": "forecast"})
    )


def build_download_frame(frame: pd.DataFrame) -> pd.DataFrame:
    columns = ["date", "store_nbr", "item_nbr"]
    for candidate in OPTIONAL_COLUMNS:
        if candidate in frame.columns:
            columns.append(candidate)
    columns.append("y_pred")
    result = frame[columns].copy()
    result["date"] = result["date"].dt.strftime("%Y-%m-%d")
    return result.reset_index(drop=True)

from pathlib import Path
import sys
import math

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pandas as pd
import streamlit as st

from app.config import (
    ALLOWED_HORIZONS,
    APP_DATA_PATH,
    APP_METRICS_PATH,
    APP_SUBTITLE,
    APP_TITLE,
    DEFAULT_SERIES,
    FORECAST_WINDOW_END,
    FORECAST_WINDOW_START,
    OPEN_DECISIONS,
    OPEN_DECISIONS_PATH,
    PREFERRED_SERIES_CANDIDATES,
)
from data.data_utils import (
    build_download_frame,
    build_plot_frame,
    filter_frame_for_horizon,
    filter_frame_for_window,
    format_series_label,
    list_available_series,
    load_app_forecast_frame,
    resolve_default_series,
)
from model.model_utils import load_metrics_summary

DECISION_EXPECTATIONS = {
    "target_series_finalized": {
        "expected": True,
        "message": "Die Zielserie ist noch nicht final festgelegt.",
    },
    "jan_to_mar_2014_fully_covered": {
        "expected": True,
        "message": "Das Forecast-Fenster Januar bis Maerz 2014 ist noch nicht voll abgedeckt.",
    },
    "official_submission_model_fixed": {
        "expected": True,
        "message": "Das offizielle Abgabemodell ist noch nicht final fixiert.",
    },
    "best_model_confirmed_by_validation_only": {
        "expected": True,
        "message": "Die Modellwahl ist noch nicht sauber validation-basiert abgesichert.",
    },
    "test_set_still_unconsumed": {
        "expected": False,
        "message": "Der Teststatus weicht vom dokumentierten Abgabestand ab.",
    },
}


def main() -> None:
    st.set_page_config(page_title=APP_TITLE, layout="wide")
    st.title(APP_TITLE)
    st.caption(APP_SUBTITLE)

    frame = load_app_forecast_frame(APP_DATA_PATH)
    metrics = load_metrics_summary(APP_METRICS_PATH)
    open_decisions = load_metrics_summary(OPEN_DECISIONS_PATH) or OPEN_DECISIONS

    if frame.empty:
        st.error("Kein app-taugliches Forecast-Artefakt gefunden.")
        st.code(str(APP_DATA_PATH))
        st.info(
            "Erzeuge zuerst ein vorbereitetes App-Artefakt fuer Jan bis Maerz 2014. "
            "Die App ist absichtlich nicht als generischer CSV-Upload gebaut."
        )
        _show_open_decisions(open_decisions)
        return

    available_series = list_available_series(frame)
    if not available_series:
        st.error("Das App-Artefakt enthaelt keine gueltigen Serien.")
        _show_open_decisions(open_decisions)
        return

    default_series = resolve_default_series(frame, (DEFAULT_SERIES, *PREFERRED_SERIES_CANDIDATES))
    labels = [format_series_label(series) for series in available_series]
    default_index = 0
    if default_series is not None:
        default_label = format_series_label(default_series)
        if default_label in labels:
            default_index = labels.index(default_label)

    selected_label = st.selectbox("Serie", labels, index=default_index)
    selected_series = available_series[labels.index(selected_label)]

    horizon_days = st.selectbox("N-Tages-Modus", ALLOWED_HORIZONS, index=2)

    series_frame = filter_frame_for_window(frame, FORECAST_WINDOW_START, FORECAST_WINDOW_END)
    series_frame = filter_frame_for_horizon(series_frame, selected_series, horizon_days)

    if series_frame.empty:
        st.warning("Fuer die gewaehlte Serie und den Horizon liegen keine Daten vor.")
        _show_open_decisions(open_decisions)
        return

    available_start = series_frame["date"].min().date()
    available_end = series_frame["date"].max().date()
    date_col_start, date_col_end = st.columns(2)
    with date_col_start:
        selected_start = st.date_input(
            "Startdatum",
            value=available_start,
            min_value=available_start,
            max_value=available_end,
        )
    with date_col_end:
        selected_end = st.date_input(
            "Enddatum",
            value=available_end,
            min_value=available_start,
            max_value=available_end,
        )

    if selected_start > selected_end:
        st.warning("Das Startdatum darf nicht nach dem Enddatum liegen.")
        _show_open_decisions(open_decisions)
        return

    series_frame = filter_frame_for_window(
        series_frame,
        selected_start.isoformat(),
        selected_end.isoformat(),
    )

    if series_frame.empty:
        st.warning("Fuer den gewaehlten Datumsbereich liegen keine Daten vor.")
        _show_open_decisions(open_decisions)
        return

    col_plot, col_table = st.columns((2, 1))

    with col_plot:
        _show_app_metrics(metrics, series_frame)
        st.subheader("Actual vs Forecast")
        plot_frame = build_plot_frame(series_frame)
        if plot_frame.empty:
            st.info("Keine plotbaren Werte vorhanden.")
        else:
            st.line_chart(plot_frame.set_index("date"))

    with col_table:
        st.subheader("Forecast-Tabelle")
        download_frame = build_download_frame(series_frame)
        st.dataframe(download_frame, use_container_width=True)
        st.download_button(
            label="CSV herunterladen",
            data=download_frame.to_csv(index=False).encode("utf-8"),
            file_name=f"forecast_store_{selected_series['store_nbr']}_item_{selected_series['item_nbr']}.csv",
            mime="text/csv",
        )

    _show_open_decisions(open_decisions)


def _show_open_decisions(open_decisions: dict) -> None:
    pending: list[str] = []
    for key, rule in DECISION_EXPECTATIONS.items():
        if key not in open_decisions:
            continue
        if open_decisions.get(key) != rule["expected"]:
            pending.append(str(rule["message"]))

    if not pending:
        return

    st.subheader("Offene fachliche Punkte")
    for message in pending:
        st.write(f"- {message}")


def _show_app_metrics(metrics: dict, series_frame: pd.DataFrame) -> None:
    if series_frame.empty or "unit_sales" not in series_frame.columns:
        return

    actual = series_frame["unit_sales"].astype(float)
    pred = series_frame["y_pred"].astype(float)
    mae = float((pred - actual).abs().mean())
    rmse = float(math.sqrt(((pred - actual) ** 2).mean()))
    bias = float((pred - actual).mean())
    pred_actual_ratio = float(pred.sum() / actual.sum()) if float(actual.sum()) else float("nan")

    st.subheader("App-Metriken")
    cols = st.columns(4)
    cols[0].metric("MAE", f"{mae:.2f}")
    cols[1].metric("RMSE", f"{rmse:.2f}")
    cols[2].metric("Mean Error Bias", f"{bias:.2f}")
    cols[3].metric("Pred/Actual Ratio", f"{pred_actual_ratio:.3f}" if not math.isnan(pred_actual_ratio) else "n/a")

    calibration_factor = metrics.get("calibration_factor") if isinstance(metrics, dict) else None
    if calibration_factor is not None:
        st.caption(
            "Bias-Korrektur aktiv: Validation-basierter Multiplikator "
            f"`{float(calibration_factor):.4f}` auf die Rohprognose."
        )


if __name__ == "__main__":
    main()

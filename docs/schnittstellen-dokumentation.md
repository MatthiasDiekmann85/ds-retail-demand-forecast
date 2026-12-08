# Schnittstellen-Dokumentation

Diese Dokumentation beschreibt alle internen und externen Schnittstellen
des Projekts. Da das Projekt keine HTTP-API ausstellt, sind die zentralen
Schnittstellen Dateiformate, Python-Funktionen und das Streamlit-UI.

## Schnittstellenuebersicht

```mermaid
flowchart LR
    KAGGLE[(Kaggle\nFavorita Dataset)] -->|CSV| RAW[data/raw/]
    RAW --> NB[Notebook-Pipeline]
    NB --> ART[(artifacts/)]
    NB --> ML[(mlruns/)]
    ART --> APP[Streamlit-App]
    APP --> BROWSER[Browser-UI]
    APP --> CSV[CSV-Download]
```

## Externe Schnittstellen

### Kaggle-Rohdaten

- **Quelle**:
  Kaggle-Wettbewerb
  [`Corporacion Favorita Grocery Sales Forecasting`](https://www.kaggle.com/competitions/favorita-grocery-sales-forecasting/data)
- **Beziehungstyp**:
  einmaliger manueller Download, keine API-Anbindung
- **Format**:
  CSV-Dateien, teilweise mehrere GB gross
- **Erwarteter Speicherort**:
  `data/raw/`
- **Pflichtdateien**:
  - `holidays_events.csv`
  - `items.csv`
  - `oil.csv`
  - `stores.csv`
  - `train.csv`
  - `transactions.csv`
- **Authentifizierung**:
  Kaggle-Konto mit Annahme der Wettbewerbsbedingungen

### Browser

- **Beziehungstyp**:
  HTTP-Verbindung des lokalen Browsers zum Streamlit-Server
- **Default-Endpunkt**:
  `http://localhost:8501`
- **Authentifizierung**:
  keine (lokaler Single-User-Betrieb)

### MLflow Tracking Store

- **Beziehungstyp**:
  Datei-Backend, nicht ueber HTTP exponiert
- **Tracking-URI**:
  `file://<projekt>/mlruns/`
- **Experimentname**:
  `favorita_time_series_forecasting`
- **Lese-Tools**:
  `mlflow ui` oder direkte Dateisystem-Inspektion

## Interne Dateischnittstellen

### `data/raw/*.csv`

Rohdateien des Kaggle-Datensatzes. Spaltenrelevante Punkte:

- `train.csv`:
  `id, date, store_nbr, item_nbr, unit_sales, onpromotion`
- `items.csv`:
  `item_nbr, family, class, perishable`
- `stores.csv`:
  `store_nbr, city, state, type, cluster`
- `transactions.csv`:
  `date, store_nbr, transactions`
- `oil.csv`:
  `date, dcoilwtico`
- `holidays_events.csv`:
  `date, type, locale, locale_name, description, transferred`

### `artifacts/01_data_foundation/02_scope_filtering/`

Erzeugt durch `02_scope_filtering.ipynb`:

- `df_train.parquet`, `df_train.csv`
- `df_items.csv`, `df_stores.csv`, `df_holiday_events.csv`,
  `df_oil.csv`, `df_transactions.csv`

Format: Parquet bzw. CSV. Inhalt: nach Scope (Guayas,
GROCERY I / BEVERAGES / CLEANING, vor 2014-04-01) gefilterte Daten.

### `artifacts/01_data_foundation/04_data_preparation/`

- `df_clean.parquet`: bereinigter Master-Datensatz
  (`4.053.133` Zeilen, `36` Spalten).
- `df_clean_sample.csv`: kleines Sample fuer manuelle Inspektion.
- `clean_summary.json`: Metadaten zur Bereinigung:

  ```json
  {
    "rows": 4053133,
    "cols": 36,
    "date_min": "2013-01-02 00:00:00",
    "date_max": "2014-03-31 00:00:00",
    "n_series": 11497,
    "zero_share": 0.3222223401008553,
    "peak_flag_share": 0.0017640674510310912
  }
  ```

### `artifacts/02_forecasting_modeling/05_feature_engineering/`

- `df_features.parquet`: vollstaendiges Feature-Frame
  (`4.053.133` Zeilen, `62` Spalten).
- `feature_summary.json`: Liste der Lag- und Rolling-Features.

### `artifacts/02_forecasting_modeling/06_modeling_basis_split/splits/`

- `train.parquet`, `valid.parquet`, `test.parquet`
- `split_meta.json`: Featurelisten, Targetname, Split-Grenzen.

`split_meta.json`-Felder (Auszug):

- `target_col_raw`: `unit_sales`
- `target_scale`: `unit_sales`
- `feature_cols_model`: vollstaendige Liste der Modellspalten
- `numeric_features`, `categorical_features`
- `valid_start`: `2014-02-04 00:00:00`
- `test_start`: `2014-03-04 00:00:00`
- `max_date`: `2014-03-31 00:00:00`
- `train_shape`, `valid_shape`, `test_shape`

### `artifacts/02_forecasting_modeling/07_baselines_classical_ts/`

- `baseline_metrics.csv`: MAE und RMSE der Baselines `naive_lag1` und
  `seasonal_naive_lag7` jeweils fuer `valid` und `test`.

### `artifacts/02_forecasting_modeling/08_ml_forecasting_model/`

- `model_bundle_xgb_baseline.joblib`,
  `model_bundle_xgb_tuned.joblib`,
  `model_bundle_lstm_baseline.joblib`
- `validation_predictions_<modell>.parquet`,
  `validation_metrics_<modell>.csv`,
  `validation_summary_<modell>.json`
- `keras_model_lstm_baseline.keras`,
  `training_history_lstm_baseline.json`
- `experiment_plan_model_candidates.csv`,
  `param_overview_model_candidates.csv`
- `validation_comparison_model_candidates.json`,
  `validation_comparison_model_candidates.csv`

### `artifacts/03_evaluation_deployment/09_evaluation_error_analysis/`

- `eval_summary.json`: ausgewaehltes Modell, Auswahlbegruendung,
  runner-up, beste klassische Baseline und Validierungsdiagnostik.

Beispielinhalt:

```json
{
  "selected_model": "xgb_tuned",
  "selected_model_type": "XGBRegressor",
  "selected_run_id": "8d6d14626c1e4b89a56b14de744828bd",
  "selection_basis": "validation",
  "selection_split": "valid",
  "selection_reason": "Bestes validation_mae und bestes validation_smape unter den Kapitel-8-Kandidaten.",
  "selected_model_metrics": {
    "validation_mae": 2.44510237369826,
    "validation_rmse": 6.532878705795095,
    "validation_bias_mean_error": 0.0895356910652852,
    "validation_smape": 1.0506805924910232,
    "validation_pred_actual_ratio": 1.0210992662609375
  }
}
```

### `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/`

Finale App-Artefakte:

- `app_forecast_frame.parquet`
- `app_metrics_summary.json`
- `open_decisions_for_app.json`
- `final_model_bundle.joblib`
- `candidate_series_metrics.csv`
- `deployment_notes.md`
- `streamlit_start.txt`

## Datenformat: `app_forecast_frame.parquet`

Zentrales Datenartefakt der App. Wird von
`data.data_utils.load_app_forecast_frame` validiert.

| Spalte | Typ | Pflicht | Beschreibung |
|--------|-----|---------|--------------|
| `date` | Timestamp | ja | Tag der Prognose |
| `store_nbr` | int | ja | Filialnummer |
| `item_nbr` | int | ja | Artikelnummer |
| `y_pred` | float | ja | Punktprognose in unit_sales |
| `unit_sales` | float | nein | tatsaechliche Verkaeufe (optional) |
| `forecast_horizon_days` | int | nein | Horizontindex je Reihe |
| `y_pred_raw` | float | nein | Rohprognose ohne Bias-Korrektur |
| `calibration_factor` | float | nein | angewendeter Kalibrierungsfaktor |

Format: Parquet (alternativ CSV oder JSON moeglich, wenn das Schema passt).

Sortierung nach Laden: `store_nbr`, `item_nbr`, `date`.

## Datenformat: `app_metrics_summary.json`

Beispielinhalt:

```json
{
  "selected_model": "xgb_tuned",
  "selection_basis": "validation",
  "selection_split": "valid",
  "selected_series": {"store_nbr": 24, "item_nbr": 115894},
  "forecast_window_start": "2014-01-01",
  "forecast_window_end": "2014-03-31",
  "forecast_horizon_days": 90,
  "validation_mae": 2.44510237369826,
  "validation_rmse": 6.532878705795095,
  "validation_bias_mean_error": 0.0895356910652852,
  "validation_pred_actual_ratio": 1.0210992662609375,
  "app_series_mae": 5.531758785247803,
  "app_series_rmse": 7.460345268249512,
  "app_series_bias": 0.0032884173560887575,
  "app_series_pred_actual_ratio": 1.0001909732818604,
  "app_frame_rows": 90,
  "available_series": 1
}
```

Wird in der App nur fuer den Kalibrierungs-Hinweis und ergaenzende
Informationen verwendet. Live-Metriken werden in der App eigenstaendig auf
dem aktuellen Filter berechnet.

## Datenformat: `open_decisions_for_app.json`

Boolesche Statusflags. Beispielinhalt:

```json
{
  "target_series_finalized": true,
  "jan_to_mar_2014_fully_covered": true,
  "official_submission_model_fixed": true,
  "best_model_confirmed_by_validation_only": true,
  "test_set_still_unconsumed": true,
  "note": "Finale App-Serie: store=24, item=115894. ..."
}
```

Verarbeitung in `app/main.py`:

- pro Key wird gegen den erwarteten Wert (`True`) geprueft
- bei Abweichung wird im Bereich `Offene fachliche Punkte` eine kurze
  Klartextmeldung eingeblendet (`DECISION_EXPECTATIONS` in `main.py`).

## Datenformat: `final_model_bundle.joblib`

Persistiert ueber `joblib.dump` aus `forecast_experiments.py`. Wichtige
Felder:

```python
{
    "pipeline": Pipeline([
        ("preprocessor", ColumnTransformer(...)),
        ("model", XGBRegressor(...))
    ]),
    "feature_cols_model": [...],
    "numeric_features_model": [...],
    "categorical_features_model": [...],
    "target_col": "unit_sales",
    "target_scale": "unit_sales",
    "model_type": "XGBRegressor",
    "params": {...},
    "trained_on": "train",
    "selection_split": "validation",
}
```

## Datenformat: CSV-Download aus der App

Ueber `data.data_utils.build_download_frame` erzeugt. Spalten in fester
Reihenfolge:

- `date` (ISO-String `YYYY-MM-DD`)
- `store_nbr`, `item_nbr`
- optionale Spalten in Reihenfolge:
  `unit_sales`, `forecast_horizon_days`, `y_pred_raw`, `calibration_factor`
- `y_pred` (letzte Spalte, immer enthalten)

Dateiname: `forecast_store_<store>_item_<item>.csv`,
MIME-Typ: `text/csv`.

## Python-API

### `data.data_utils`

| Funktion | Eingaben | Rueckgabe |
|----------|----------|-----------|
| `load_app_forecast_frame(path)` | `pathlib.Path` zu Parquet, CSV oder JSON | `pd.DataFrame` (sortiert, validiert) |
| `list_available_series(frame)` | `pd.DataFrame` | `list[dict[str, int]]` |
| `resolve_default_series(frame, candidates)` | `pd.DataFrame`, Iterable von `{store_nbr, item_nbr}` | `dict[str, int]` oder `None` |
| `format_series_label(series)` | `dict[str, int]` | `str` `"Store X / SKU Y"` |
| `filter_frame_for_window(frame, start, end)` | `pd.DataFrame`, ISO-String, ISO-String | `pd.DataFrame` |
| `filter_frame_for_horizon(frame, series, horizon_days)` | `pd.DataFrame`, `{store_nbr, item_nbr}`, int | `pd.DataFrame` |
| `build_plot_frame(frame)` | `pd.DataFrame` | `pd.DataFrame` (`date`, `actual`, `forecast`) |
| `build_download_frame(frame)` | `pd.DataFrame` | `pd.DataFrame` mit fest sortierten Spalten |

Fehlerverhalten:

- `load_app_forecast_frame` wirft `ValueError`, wenn Pflichtspalten fehlen.
- Andere Funktionen geben bei leerem Input ein leeres DataFrame zurueck.

### `model.model_utils`

| Funktion | Eingaben | Rueckgabe |
|----------|----------|-----------|
| `load_model_bundle(path)` | `Path` | `dict` (joblib-Inhalt) |
| `to_unit_sales(values)` | `np.ndarray` | `np.ndarray` (geklippt auf `>= 0`) |
| `predict_frame(input_df, bundle)` | `pd.DataFrame`, Bundle-Dict | `pd.DataFrame` mit Spalte `y_pred` |
| `load_metrics_summary(path)` | `Path` | `dict` oder `{}` |

### `model.forecast_experiments`

Wichtige oeffentliche Funktionen:

- `configure_mlflow(root_dir)`
- `load_chapter8_model_configs(root_dir, config_path=None)`
- `build_experiment_plan_frame(configs)`,
  `build_param_overview_frame(configs)`
- `load_split_artifacts(split_dir, include_test=False)`
- `build_preprocessor(numeric_features, categorical_features)`
- `run_xgb_validation_experiment(...)`
- `run_lstm_validation_experiment(...)`
- `run_validation_experiment_from_config(...)`
- `build_comparison_summary(results)`,
  `comparison_to_frame(comparison)`

Diese Funktionen erwarten `pathlib.Path`-Objekte und ein konsistentes
`split_meta.json`-Schema (siehe oben).

## CLI-Schnittstelle

- `python -m model.run_mlflow_experiments` oder
  `python model/run_mlflow_experiments.py`:
  fuehrt den vollstaendigen Kapitel-8-Lauf aus, erzeugt MLflow-Runs unter
  `mlruns/` und Vergleichsartefakte unter
  `artifacts/02_forecasting_modeling/08_ml_forecasting_model/`.
- `streamlit run app/main.py`:
  startet die finale Streamlit-Anwendung.
- `mlflow ui` (optional):
  oeffnet das MLflow-UI auf `http://localhost:5000`.

## Streamlit-UI

Bedienelemente:

| Widget | Verhalten |
|--------|-----------|
| `Serie` | Selectbox mit den verfuegbaren Serien. Default: erste Serie aus `PREFERRED_SERIES_CANDIDATES`, fallback alphabetisch. |
| `N-Tages-Modus` | Selectbox mit `(7, 14, 28, 90)`. Default: `28` (Index 2). |
| `Startdatum` | Date-Input innerhalb der verfuegbaren Grenzen. |
| `Enddatum` | Date-Input innerhalb der verfuegbaren Grenzen. |
| `CSV herunterladen` | Download-Button. Liefert die aktuell sichtbaren Tagesprognosen als CSV. |

Anzeigeelemente:

- `App-Metriken`: vier Live-Kennzahlen (MAE, RMSE, Mean Error Bias,
  Pred/Actual Ratio).
- `Actual vs Forecast`: Streamlit `st.line_chart`.
- `Forecast-Tabelle`: Streamlit `st.dataframe`.
- `Offene fachliche Punkte`: nur sichtbar, wenn `open_decisions` vom
  erwarteten Zustand abweicht.

## Externe Dienste und Abhaengigkeiten

| Dienst | Verwendung | Pflicht / Optional |
|--------|------------|--------------------|
| Kaggle Competition Dataset | Datenquelle | Pflicht fuer Pipeline-Reproduktion, optional fuer reine App-Nutzung |
| MLflow (lokal) | Tracking | Pflicht fuer Kapitel 8 |
| Streamlit (lokal) | UI | Pflicht fuer die App |
| TensorFlow / Keras | LSTM-Kandidat | Pflicht nur fuer den LSTM-Lauf in Kapitel 8 |
| XGBoost | finales Modell | Pflicht fuer Pipeline und (sofern Re-Inferenz) auch fuer die App |
| Browser (Chrome, Firefox, Edge) | App-Frontend | Pflicht |

## Authentifizierung / Autorisierung

- Die App laeuft lokal ohne Authentifizierung.
- MLflow laeuft als lokales File-Backend ohne Login.
- Externe Quellen (Kaggle) erfordern lediglich beim einmaligen Download
  einen authentifizierten Kaggle-Account.

## Verweise

- Fachlicher Kontext: siehe [fachkonzept.md](fachkonzept.md).
- Pipeline und Komponenten: siehe
  [architekturhandbuch.md](architekturhandbuch.md).
- Betriebliche Details: siehe [betriebshandbuch.md](betriebshandbuch.md).

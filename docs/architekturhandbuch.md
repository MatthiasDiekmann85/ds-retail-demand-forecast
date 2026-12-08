# Architekturhandbuch

## Architekturueberblick

Die Architektur des Projekts ist bewusst zweigeteilt:

- eine **Pipeline-Schicht** in Notebooks und ergaenzenden Python-Modulen, die
  aus Rohdaten reproduzierbare Artefakte erzeugt,
- eine **App-Schicht** in Streamlit, die die finalen Artefakte einer einzelnen
  Serie lokal anzeigt.

Beide Schichten sind ueber das Dateisystem entkoppelt. Die App kennt keine
Modelltrainings-Details und besitzt keine direkte Abhaengigkeit zu
Trainings-Bibliotheken wie XGBoost oder TensorFlow.

```mermaid
flowchart TB
    subgraph Pipeline_Layer["Pipeline-Schicht (Notebooks und Python-Module)"]
        N1[01-04 Daten:\nImport, Scope, EDA, Cleaning]
        N2[05 Feature Engineering]
        N3[06 Train-Valid-Test-Split]
        N4[07 Klassische Baselines]
        N5[08 ML-Forecast-Modelle\nXGBoost und LSTM]
        N6[09 Evaluation und Modellwahl]
        N7[10 Streamlit-Readiness]
        N1 --> N2 --> N3 --> N4
        N3 --> N5 --> N6 --> N7
    end

    subgraph Artifact_Storage["Artefaktablage"]
        A1[(artifacts/01_data_foundation)]
        A2[(artifacts/02_forecasting_modeling)]
        A3[(artifacts/03_evaluation_deployment)]
        M1[(mlruns/)]
    end

    subgraph App_Layer["App-Schicht (Streamlit)"]
        APP[app/main.py]
        CFG[app/config.py]
        DAT[data/data_utils.py]
        MOD[model/model_utils.py]
        APP --> CFG
        APP --> DAT
        APP --> MOD
    end

    N1 --> A1
    N2 --> A2
    N3 --> A2
    N5 --> A2
    N5 --> M1
    N6 --> A3
    N7 --> A3
    A3 --> APP
```

## Schichten und Verantwortlichkeiten

### 1. Datenbasis

- Speicherort: `data/raw/`
- Inhalte: Rohdateien aus dem Kaggle-Wettbewerb
- Verantwortlich: bereitstellender Nutzer / Pipeline-Entwickler
- Format: CSV

### 2. Pipeline-Schicht

- Speicherort: `notebooks/` und `model/`
- Inhalte:
  - drei Notebook-Phasen (Datenfundament, Modellierung, Evaluation/Deployment)
  - `model/forecast_experiments.py` als ausgelagerte, testbare Logik
- Verantwortung: nachvollziehbare Datenaufbereitung, Modelltraining,
  Evaluierung und Artefakterstellung
- Tracking: lokales MLflow unter `mlruns/`

### 3. Artefaktablage

- Speicherort: `artifacts/`
- Strukturierung kapitelweise:
  - `artifacts/01_data_foundation/`
  - `artifacts/02_forecasting_modeling/`
  - `artifacts/03_evaluation_deployment/`
- Persistente Formate: Parquet, CSV, JSON, joblib, Keras
- Rolle: stabile Schnittstelle zwischen Pipeline und App

### 4. App-Schicht

- Speicherort: `app/`, `data/`, `model/`
- Eintrittspunkt: `app/main.py`
- Konfiguration: `app/config.py`
- Datenzugriff: `data/data_utils.py`
- Modellzugriff: `model/model_utils.py`
- Frontend: Streamlit
- Verantwortung: Visualisierung, Filterung, Export der finalen
  Forecast-Tabelle

## Komponentenbeschreibung

### Streamlit-App `app/main.py`

Verantwortlich fuer den UI-Lebenszyklus:

- konfiguriert Streamlit (`page_config`, Titel, Untertitel)
- laedt das App-Forecast-Frame, die Metrik-Summary und den
  `open_decisions`-Status
- baut die Auswahlfelder: Serie, N-Tages-Modus, Startdatum, Enddatum
- ruft die Filterfunktionen `filter_frame_for_window` und
  `filter_frame_for_horizon` auf
- zeigt vier Live-Metriken, das Forecast-Diagramm und die Tabelle
- bietet einen CSV-Download an
- blendet bei nicht erfuellten Abgabezustaenden offene fachliche Punkte ein

### App-Konfiguration `app/config.py`

Zentrale Konstanten:

- `ROOT_DIR`, `ARTIFACTS_DIR`, `DEPLOYMENT_ARTIFACTS`
- `APP_DATA_PATH`, `APP_METRICS_PATH`, `OPEN_DECISIONS_PATH`,
  `MODEL_BUNDLE_PATH`
- `APP_TITLE`, `APP_SUBTITLE`
- `FORECAST_WINDOW_START`, `FORECAST_WINDOW_END`
- `ALLOWED_HORIZONS = (7, 14, 28, 90)`
- `DEFAULT_SERIES = {"store_nbr": 24, "item_nbr": 115894}`
- `OPEN_DECISIONS`: Default-Erwartungen fuer die fachlichen Statusflags

### Datenzugriff `data/data_utils.py`

Reine Funktionsmodule, keine I/O ueber Streamlit:

- `load_app_forecast_frame(path)`:
  laedt Parquet, CSV oder JSON, prueft auf Pflichtspalten
  (`date`, `store_nbr`, `item_nbr`, `y_pred`), sortiert nach Serie und
  Datum.
- `list_available_series(frame)`:
  liefert die in der Tabelle vorhandenen Serien.
- `resolve_default_series(frame, preferred_candidates)`:
  bevorzugt die fachlich gewuenschten Serien, faellt auf alphabetisch
  kleinste Serie zurueck.
- `format_series_label(series)`:
  liefert das UI-Label `Store X / SKU Y`.
- `filter_frame_for_window(frame, start, end)`:
  schneidet das Forecast-Frame auf das Datumsfenster.
- `filter_frame_for_horizon(frame, series, horizon_days)`:
  beschraenkt entweder ueber die Spalte `forecast_horizon_days` oder
  ueber das relative Datum auf die ersten N Tage.
- `build_plot_frame(frame)`:
  bereitet ein langes DataFrame fuer das Line-Chart auf
  (`actual`, `forecast`).
- `build_download_frame(frame)`:
  bereitet die Tabelle fuer den CSV-Download vor.

### Modellzugriff `model/model_utils.py`

- `load_model_bundle(path)`:
  laedt das joblib-Bundle mit Pipeline und Featurelisten.
- `to_unit_sales(values)`:
  klippt Werte auf `>= 0`.
- `predict_frame(input_df, bundle)`:
  liest die `feature_cols_model` aus dem Bundle und macht eine
  Re-Inferenz auf einem Feature-Frame.
- `load_metrics_summary(path)`:
  laedt eine JSON-Metrikdatei. Liefert `{}` zurueck, wenn die Datei nicht
  existiert.

### Trainings- und Trackinglogik `model/forecast_experiments.py`

Funktional gegliedert:

- `configure_mlflow(root_dir)`:
  legt Tracking-URI und Experimentname an.
- `load_chapter8_model_configs(root_dir, config_path=None)`:
  laedt und validiert die JSON-Liste der Modellkandidaten.
- `build_experiment_plan_frame`, `build_param_overview_frame`:
  baut Uebersichts-DataFrames fuer Reporting.
- `load_split_artifacts(split_dir, include_test=False)`:
  laedt `train`, `valid` (optional `test`) und die Split-Metadaten.
- `build_preprocessor(numeric_features, categorical_features)`:
  ColumnTransformer mit Imputer, OneHotEncoder.
- `run_xgb_validation_experiment(...)`:
  trainiert eine XGBoost-Pipeline, schreibt Bundle und
  Validation-Artefakte und loggt alles in MLflow.
- `run_lstm_validation_experiment(...)`:
  optional, fokussierter LSTM-Vergleich auf den umsatzstaerksten
  Serien.
- `run_validation_experiment_from_config(...)`:
  Dispatcher anhand des `model_type` in der Konfiguration.
- `build_comparison_summary` und `comparison_to_frame`:
  aggregieren die Ergebnisse.

### Orchestrierung `model/run_mlflow_experiments.py`

CLI-Eintrittspunkt fuer den vollstaendigen Kapitel-8-Lauf. Erzeugt:

- `experiment_plan_model_candidates.csv`
- `param_overview_model_candidates.csv`
- `validation_comparison_model_candidates.json`
- `validation_comparison_model_candidates.csv`

### Notebook-Pipeline `notebooks/`

Logische Phasen:

- **01_data_foundation**:
  Import (`01_setup_import`), Scope-Filterung (`02_scope_filtering`),
  EDA (`03_eda`), Datenaufbereitung (`04_data_preparation`).
- **02_forecasting_modeling**:
  Feature Engineering (`05_feature_engineering`),
  Train-Valid-Test-Split (`06_modeling_basis_split`),
  klassische Baselines (`07_baselines_classical_ts`),
  ML-Forecast-Kandidaten (`08_ml_forecasting_model`).
- **03_evaluation_deployment**:
  Modellwahl und Fehleranalyse (`09_evaluation_error_analysis`),
  Streamlit-Readiness und finale App-Artefakte (`10_streamlit_readiness_deployment`).

## Zusammenspiel der Komponenten

```mermaid
sequenceDiagram
    participant U as Nutzer
    participant ST as Streamlit (app/main.py)
    participant CFG as app/config.py
    participant DAT as data/data_utils.py
    participant MOD as model/model_utils.py
    participant FS as Dateisystem (artifacts/)

    U->>ST: streamlit run app/main.py
    ST->>CFG: Konstanten laden
    ST->>DAT: load_app_forecast_frame(APP_DATA_PATH)
    DAT->>FS: Parquet einlesen
    ST->>MOD: load_metrics_summary(APP_METRICS_PATH)
    MOD->>FS: JSON einlesen
    ST->>MOD: load_metrics_summary(OPEN_DECISIONS_PATH)
    ST->>U: Render UI (Selectboxen, Date-Inputs)
    U->>ST: Filter aendert sich (Serie, Horizont, Datum)
    ST->>DAT: filter_frame_for_window / filter_frame_for_horizon
    ST->>DAT: build_plot_frame / build_download_frame
    ST->>U: Plot, Tabelle, Metriken, CSV-Download
```

## Eingesetzte Patterns

- **Pipeline / ETL-Pattern**:
  Notebooks erzeugen kapitelweise Artefakte. Jedes Notebook hat klar
  definierte Eingangs- und Ausgangsdateien.
- **Configuration-as-Data**:
  `model/chapter8_model_configs.json` definiert Modellkandidaten
  deklarativ. `app/config.py` zentralisiert Pfade und UI-Konstanten.
- **Separation of Concerns**:
  - `app/`: nur UI
  - `data/`: nur Daten- und Filterlogik
  - `model/`: nur Inferenz, Training und Metriken
- **Dispatcher-Pattern**:
  `run_validation_experiment_from_config` waehlt anhand `model_type`
  zwischen XGBoost- und LSTM-Pipeline.
- **Pipeline-Object** (sklearn):
  `Pipeline([("preprocessor", ColumnTransformer), ("model", XGBRegressor)])`
  bildet Preprocessing und Inferenz konsistent ab.
- **Artefakt-Zentrale**:
  Das Dateisystem mit `artifacts/` und `mlruns/` ist die einzige
  Schnittstelle zwischen Pipeline und App.
- **Cleanup-by-Clipping**:
  Inferenzwerte werden konsequent ueber `to_unit_sales` auf `>= 0` geklippt.
- **Reactive UI**:
  Streamlit reagiert ohne expliziten State-Layer auf Widget-Aenderungen
  und rendert die abhaengigen Bereiche neu.

## Skalierbarkeits- und Erweiterungsueberlegungen

### Vertikale Erweiterung (mehr Daten)

- Die Pipeline arbeitet vollstaendig auf Parquet. Eine Erhoehung des
  Datenvolumens ist primaer durch den Arbeitsspeicher begrenzt.
- Fuer deutlich groessere Datensaetze koennten die Notebooks auf
  partitioniertes Lesen (`pyarrow.dataset`) oder verteilte Frameworks wie
  Dask oder Spark migriert werden.

### Horizontale Erweiterung (mehr Serien)

- Die App ist absichtlich auf eine Serie zugeschnitten, aber
  `data_utils.list_available_series` und `resolve_default_series` sind
  bereits multi-serien-faehig.
- Eine Erweiterung erfordert nur, dass das `app_forecast_frame.parquet`
  mehrere Serien enthaelt. Die UI-Komponente fuer die Serie-Auswahl
  funktioniert dann automatisch ueber Streamlit-Selectboxen.

### Erweiterung um neue Modellkandidaten

- Neue Modelle koennen ueber einen weiteren Eintrag in
  `model/chapter8_model_configs.json` aufgenommen werden.
- Ein neuer `model_type` benoetigt zusaetzlich:
  - eine Trainingsfunktion analog zu `run_xgb_validation_experiment`
  - eine Erweiterung des Dispatchers
    `run_validation_experiment_from_config`

### Erweiterung um Live-Inferenz

- Falls die App eigenstaendig Vorhersagen rechnen soll, kann das
  Modell-Bundle (`final_model_bundle.joblib`) ueber `predict_frame` aus
  `model/model_utils.py` aktiviert werden.
- Die App muesste dann ein Feature-Frame vorbereiten und besaesse eine
  Laufzeitabhaengigkeit zu XGBoost und scikit-learn.

### Erweiterung um persistente Konfiguration und Mehrnutzer-Betrieb

- Streamlit ist auf Single-User-Sessions ausgelegt. Fuer einen
  Mehrnutzer-Betrieb sollte ein produktionsreifes Frontend (z. B. FastAPI
  Backend mit React Frontend) vorgesehen werden.
- Authentifizierung und Autorisierung sind aktuell nicht implementiert,
  weil die App lokal genutzt wird.

### Erweiterung um Monitoring

- Modellqualitaet im Betrieb laesst sich ueber regelmaessige Neu-Berechnung
  der App-Metriken auf neuen Ist-Daten und einen MLflow-Eintrag tracken.
- Drift-Detection auf Featureverteilungen ist im aktuellen Stand nicht
  implementiert.

## Architektonische Verweise

- Detaillierte Schnittstellen: siehe
  [schnittstellen-dokumentation.md](schnittstellen-dokumentation.md).
- Algorithmische und technische Hintergruende: siehe
  [technisches-konzept.md](technisches-konzept.md).
- Betriebsfragen und Troubleshooting: siehe
  [betriebshandbuch.md](betriebshandbuch.md).

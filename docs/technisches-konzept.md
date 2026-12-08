# Technisches Konzept

## Ueberblick

Das Projekt besteht aus drei zusammenhaengenden Schichten:

1. einer **Notebook-Pipeline**, die aus den Rohdaten ueber Scope-Filterung,
   EDA, Datenaufbereitung, Feature Engineering, Splitting und Modellierung
   konsistente Artefakte erzeugt,
2. einem **Trainings- und Tracking-Layer** mit Scikit-Learn-Pipelines und
   MLflow als lokalem Tracking-Store und
3. einer **lokalen Streamlit-Anwendung**, die die finalen Artefakte einer
   einzelnen Serie aufruft und visualisiert.

## Technologie-Stack mit Begruendung

| Bereich              | Technologie    | Begruendung |
|----------------------|----------------|-------------|
| Sprache              | Python 3.10+   | Standard fuer Data Science, vorhandenes Oekosystem, Lesbarkeit |
| Datenverarbeitung    | pandas, numpy  | tabellarische Verarbeitung grosser Time-Series-Daten |
| Persistenz           | pyarrow / parquet | spaltenorientiertes Format fuer schnelle, kompakte Speicherung der Feature-Frames |
| Klassische ML        | scikit-learn   | Pipelines, ColumnTransformer, Imputer, Encoder, Metriken |
| Gradient Boosting    | XGBoost        | starkes Baseline-Modell fuer tabellarische Time-Series, robust, schnell |
| Deep Learning        | TensorFlow / Keras | LSTM-Vergleichsbaseline fuer Sequenzmodellierung |
| Klassische Zeitreihen| statsmodels    | klassische Baselines (naive, seasonal naive) in Kapitel 7 |
| Tracking             | MLflow         | reproduzierbare Experimentvergleiche, Parameter- und Metrik-Logging |
| Modell-Persistenz    | joblib         | Speichern und Laden von sklearn-Pipelines inkl. Preprocessor |
| Visualisierung       | matplotlib, seaborn | Diagramme in Notebooks und Evaluierungen |
| App-Frontend         | Streamlit      | schnelle, lokal lauffaehige Demand-Planning-Demo ohne eigene Web-Infrastruktur |
| Notebook-Plattform   | Jupyter        | dokumentationsfreundliche, schrittweise Pipeline-Ausfuehrung |
| Beschaffung extern   | requests, gdown| optional fuer Beschaffung der Rohdaten oder Hilfsdateien |

Die genauen Mindestversionen sind nicht festgepinnt. `requirements.txt`
listet die Pakete bewusst ohne Versionsangabe, damit das Projekt lokal mit
aktuellen Releases laeuft.

## Systemuebersicht

```mermaid
flowchart LR
    A[Rohdaten Kaggle\n data/raw/] --> B[Notebook-Pipeline]
    B --> C[Zwischenartefakte\n artifacts/01_data_foundation]
    C --> D[Feature Engineering\n artifacts/02_forecasting_modeling/05]
    D --> E[Train/Valid/Test-Splits\n artifacts/02_forecasting_modeling/06]
    E --> F[Modelltraining\n forecast_experiments.py]
    F --> G[MLflow Runs\n mlruns/]
    F --> H[Modell-Bundles\n artifacts/02_forecasting_modeling/08]
    H --> I[Evaluation\n notebooks/03/09_evaluation_error_analysis]
    I --> J[App-Artefakte\n artifacts/03_evaluation_deployment/10]
    J --> K[Streamlit-App\n app/main.py]
```

## Komponentenstruktur

Die wichtigsten Quellordner und ihre Verantwortungen:

- `app/`:
  Streamlit-spezifische UI- und Steuerlogik.
  - `app/main.py`: Streamlit-Eintrittspunkt, baut die Seitenstruktur,
    bindet Widgets an Filter- und Plot-Logik und blendet offene fachliche
    Punkte ein.
  - `app/config.py`: zentrale Pfade zu Artefakten, App-Titel, Default-Serie,
    erlaubte Horizonte und Forecast-Fenster.
- `data/`:
  Datenzugriff fuer die App und die Pipeline.
  - `data/data_utils.py`: Laden des App-Forecast-Frames, Validierung der
    Pflichtspalten, Filter nach Serie, Fenster und Horizont, Vorbereitung
    von Plot- und Download-Frames.
  - `data/raw/`: Speicherort der Kaggle-Rohdateien fuer die Pipeline.
- `model/`:
  Modelltraining, Evaluierung und Inferenz.
  - `model/forecast_experiments.py`: enthaelt die Trainingsfunktionen
    `run_xgb_validation_experiment`, `run_lstm_validation_experiment`,
    den MLflow-Setup, das Preprocessing und die Metrikenberechnung.
  - `model/run_mlflow_experiments.py`: orchestriert den vollstaendigen
    Kapitel-8-Lauf aus der CLI.
  - `model/run_raw_target_comparison.py`: Kompatibilitaets-Wrapper fuer
    historische Aufrufe; ruft `run_mlflow_experiments.main()` auf.
  - `model/model_utils.py`: Inferenz-Bundle laden, Predict-Helfer fuer ein
    Eingabe-Frame, `to_unit_sales` (Negativ-Clipping), JSON-Metrik-Loader.
  - `model/chapter8_model_configs.json`: deklarative Liste der
    Modellkandidaten (`xgb_baseline`, `xgb_tuned`, `lstm_baseline`).
- `notebooks/`:
  reproduzierbare Pipeline in drei Phasen (`01_data_foundation`,
  `02_forecasting_modeling`, `03_evaluation_deployment`).
- `artifacts/`:
  generierte Artefakte pro Notebook (Parquet, CSV, JSON, joblib).
- `mlruns/`:
  lokaler MLflow-Tracking-Store. Tracking-URI wird in
  `configure_mlflow()` aufgesetzt.

## Datenmodelle / Datenstrukturen

### Eingangs-Rohdaten

| Datei | Spalten (Auszug) | Rolle |
|-------|------------------|-------|
| `train.csv` | `id`, `date`, `store_nbr`, `item_nbr`, `unit_sales`, `onpromotion` | tagesgenaue Verkaeufe |
| `items.csv` | `item_nbr`, `family`, `class`, `perishable` | Artikelstammdaten |
| `stores.csv` | `store_nbr`, `city`, `state`, `type`, `cluster` | Filialstammdaten |
| `transactions.csv` | `date`, `store_nbr`, `transactions` | Filialtransaktionen pro Tag |
| `oil.csv` | `date`, `dcoilwtico` | Oelpreisreihe |
| `holidays_events.csv` | `date`, `type`, `locale`, `locale_name`, `description`, `transferred` | Kalender, Feiertage, Events |

### Bereinigter Datensatz (`df_clean.parquet`)

- Zeilen: `4.053.133`, Spalten: `36`
- Zeitraum: `2013-01-02` bis `2014-03-31`
- Serien: `11.497` Store-SKU-Kombinationen
- Nullanteilsquote: `~32,22 %`
- Peak-Flag-Quote: `~0,18 %`
- Zielspalte: `unit_sales`

### Feature-Frame (`df_features.parquet`)

- Zeilen: `4.053.133`, Spalten: `62`
- Lag-Features: `lag_1`, `lag_7`, `lag_14`, `lag_28`
- Rolling-Features: `rolling_mean_7`, `rolling_mean_14`, `rolling_std_7`,
  `rolling_max_14`
- Zeitfeatures: Jahr, Quartal, Monat, Kalenderwoche, Tag, Wochentag,
  Jahrestag, Wochenende, Monatsanfang, Monatsende
- Zyklische Features: `dow_sin`, `dow_cos`, `month_sin`, `month_cos`
- Kontextfeatures: `family`, `city`, `state`, `type`, `cluster`, `class`,
  `is_holiday_any`, `is_event_any`, `holiday_type_primary`,
  `holiday_row_count`, `holiday_transferred_any`,
  `days_since_first_date`

### Splits (`splits/`)

- `train.parquet`: `3.156.623` Zeilen, alles bis `2014-02-03`
- `valid.parquet`: `296.227` Zeilen, ab `2014-02-04`
- `test.parquet`: `281.125` Zeilen, ab `2014-03-04` bis `2014-03-31`
- `split_meta.json`: Feature-Listen, kategoriale vs. numerische Spalten,
  Target-Spalte, Split-Grenzen.

### App-Forecast-Frame (`app_forecast_frame.parquet`)

- Pflichtspalten: `date`, `store_nbr`, `item_nbr`, `y_pred`
- Optionale Spalten: `unit_sales`, `forecast_horizon_days`, `y_pred_raw`,
  `calibration_factor`
- Zeilen im finalen Stand: `90` (1. Januar bis 31. Maerz 2014)
- Reine App-Daten der finalen Serie `Store 24 / SKU 115894`

### Modell-Bundle (`final_model_bundle.joblib`)

Enthalten sind unter anderem:

- `pipeline`: vollstaendige sklearn-Pipeline mit ColumnTransformer und
  XGBoost-Regressor
- `feature_cols_model`: in Reihenfolge erwartete Feature-Spalten
- `numeric_features_model`, `categorical_features_model`
- `target_col`, `target_scale`
- `model_type`: `XGBRegressor`
- `params`: verwendete Hyperparameter
- `trained_on`: `train`
- `selection_split`: `validation`

### Metrik-Artefakte

- `app_metrics_summary.json`: enthaelt Modellname, Auswahlbasis, finale
  Serie, Validation- und App-Serie-Metriken sowie den Hinweis auf
  `available_series`.
- `eval_summary.json`: detaillierte Modellauswahl, runner-up, beste
  klassische Baseline, Validierungsdiagnostik und Verweise auf
  Validation-Predictions.
- `open_decisions_for_app.json`: boolesche Statusflags, ob die Abgabe
  fachlich abgeschlossen ist.

## Wichtige Algorithmen und Verarbeitungslogik

### Scope-Filterung

Die Pipeline grenzt frueh den Datensatz auf den fachlichen Scope ein:

- nur Filialen mit `state == "Guayas"`
- nur Artikel mit `family in {"GROCERY I", "BEVERAGES", "CLEANING"}`
- nur Datensaetze mit `date < "2014-04-01"`

Damit bleiben Modellierung, Evaluation und App im selben fachlichen Rahmen.

### Bereinigung

- Negative oder unplausible Absatzwerte werden auf nicht-negative Werte
  begrenzt.
- Fehlende Kalendertage je Serie werden explizit als Nullverkaufstage
  modelliert.
- Peak-Tage werden ueber eine Flag markiert, aber nicht entfernt.
- Holiday- und Event-Informationen werden als Kalenderfeatures uebernommen
  (u. a. `is_holiday_any`, `holiday_type_primary`).
- Oildaten werden als imputierte Tagesreihe mit Missing-Flag integriert,
  sind aber nicht zentral fuer das Modell.

### Feature Engineering

Aus dem bereinigten Panel werden 62 Spalten erzeugt. Wichtige Gruppen:

- Zeitfeatures aus dem Datum
- Zyklische Encodings ueber Sinus/Cosinus
- Lag- und Rolling-Statistiken pro Serie
- Kontextfeatures aus Store-, Item-, Familien-, Cluster- und Holiday-Daten

### Train-Valid-Test-Split

Der Split ist streng zeitbasiert, um Leakage zu verhindern:

- Train: bis einschliesslich `2014-02-03`
- Validation: ab `2014-02-04`
- Test: ab `2014-03-04` (Holdout, nicht fuer Modellwahl)

Die Split-Grenzen sind in `splits/split_meta.json` festgehalten.

### Preprocessing

`forecast_experiments.build_preprocessor` erzeugt einen ColumnTransformer:

- numerische Spalten: `SimpleImputer(strategy="median")`
- kategoriale Spalten: `SimpleImputer(strategy="most_frequent")` und
  `OneHotEncoder(handle_unknown="ignore")`

Spalten wie `class` und `cluster` werden trotz numerischer Speicherung
zwangsweise als kategorisch behandelt.

### Modellkandidaten

`chapter8_model_configs.json` definiert die Kandidatenliste:

- `xgb_baseline`: 100 Trees, Tiefe 5, LR 0.1
- `xgb_tuned`: 300 Trees, Tiefe 6, LR 0.05, Subsample 0.8,
  ColSample 0.8, Reg-L1 0.1, Reg-L2 2.0, min_child_weight 5
- `lstm_baseline`: Lookback 28, Top 50 Serien, max 50.000 Trainingsfenster,
  Embedding-freier LSTM mit 32 Units, Dropout 0.1, 5 Epochen

Negative Modellausgaben werden ueber `to_unit_sales` auf `>= 0` geklippt.

### Validation und Modellwahl

Die Validierung wird pro Kandidat berechnet und in MLflow geloggt. Eine
Run-Pipeline:

1. Daten und `split_meta.json` werden aus `splits/` geladen.
2. Preprocessing-Pipeline wird gebaut.
3. Trainings-DataFrame wird in den Pipeline-Fit gegeben.
4. Validation-Predictions werden berechnet, in
   `validation_predictions_<modell>.parquet` abgelegt.
5. Metriken werden per `compute_validation_summary` berechnet:
   `validation_mae`, `validation_rmse`, `validation_bias_mean_error`,
   `validation_smape`, `validation_pred_actual_ratio`,
   `validation_underforecast_pct`.
6. Alle Metriken und Parameter werden in MLflow geloggt.
7. Aus den Kandidatenruns wird ueber das Notebook
   `09_evaluation_error_analysis.ipynb` der finale Run
   (`xgb_tuned`, Run-ID `8d6d14626c1e4b89a56b14de744828bd`) bestimmt.

### Deployment-Inferenz

Die App verwendet das bereits trainierte Modell. Inferenz findet **nicht** in
der App selbst statt; stattdessen liest sie das vorbereitete
`app_forecast_frame.parquet`. Das vereinfacht die App-Architektur, eliminiert
zur Laufzeit Featureberechnung und sichert die Reproduzierbarkeit der
Prognose.

`model/model_utils.py` enthaelt aber eine `predict_frame`-Funktion, die fuer
einen Re-Inferenzlauf direkt auf einem Feature-Frame benutzt werden kann.

## Designentscheidungen und deren Begruendung

- **App-Scope auf eine Serie**:
  Die App liefert eine fokussierte, fachlich gepruefte Demand-Planning-Demo
  statt eines generischen Tools. Dadurch sind die Anforderungen,
  Datenpfade und Metriken klar und nachvollziehbar.
- **Validation-basierte Modellwahl**:
  Der Testsplit bleibt als separater Holdout reserviert. Dadurch ist eine
  spaetere, unverzerrte Bewertung des finalen Modells moeglich.
- **Vorberechneter Forecast-Frame statt Live-Inferenz**:
  Reduziert die App-Komplexitaet, stellt sicher, dass der gezeigte Forecast
  exakt mit dem evaluierten Modell uebereinstimmt, und vermeidet
  Laufzeitabhaengigkeiten von schweren ML-Bibliotheken in der App.
- **MLflow lokal**:
  Vermeidet externe Abhaengigkeiten, halt das Projekt komplett lokal
  reproduzierbar und ermoeglicht trotzdem strukturierte Experimentvergleiche.
- **Notebook-zentrierte Pipeline**:
  Die schrittweise Sichtbarkeit jeder Verarbeitungsstufe ist fuer die
  fachliche und akademische Pruefung wichtig und unterstuetzt die
  Diskussion einzelner Entscheidungen.
- **Parquet als zentrales Datenformat**:
  Kompakte Speicherung grosser Tabellen, schnelle Lese-Performance, gut
  geeignet fuer den iterativen Notebook-Workflow.
- **`unit_sales` als Zielvariable**:
  fachlich direkt interpretierbar, in derselben Einheit wie der spaetere
  Planungswert. Negative Modellausgaben werden ueber Clipping verhindert.
- **Klassische Baselines im Vergleich**:
  `naive_lag1` und `seasonal_naive_lag7` werden in Kapitel 7 berechnet und
  dienen als fachlicher Sanity-Check fuer die ML-Modelle.
- **Bias-Korrektur in der App-Anzeige**:
  Falls ein validation-basierter Kalibrierungsfaktor verfuegbar ist, wird er
  als Caption eingeblendet, damit der Anwender weiss, dass die Rohprognose
  multiplikativ korrigiert wurde.

## Verweise

- Architektur und Komponentenbeschreibung: siehe
  [architekturhandbuch.md](architekturhandbuch.md).
- Schnittstellen und Datenformate: siehe
  [schnittstellen-dokumentation.md](schnittstellen-dokumentation.md).
- Betrieb und Konfiguration: siehe
  [betriebshandbuch.md](betriebshandbuch.md).

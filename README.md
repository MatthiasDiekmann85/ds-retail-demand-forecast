# Retail Demand Forecast

Lokales Forecast-Projekt fuer eine Streamlit-basierte Demand-Planning-Demo
fuer den ecuadorianischen Bundesstaat Guayas. Auf Basis des
Kaggle-Wettbewerbs *Corporacion Favorita Grocery Sales Forecasting* wird eine
vollstaendige lokale Pipeline von Rohdaten bis zur Streamlit-App umgesetzt.

## Projektursprung und Abgrenzung

Dieses Repository ist die modularisierte und lokal reproduzierbare Umsetzung
des Term-8-Time-Series-Projekts. Modellierung, Evaluationsstrategie und
App-Scope wurden fuer die finale Guayas-Demand-Planning-Demo angepasst.

Das Repository enthaelt ausschliesslich den finalen Projektstand. Private
Lernunterlagen, Originalnotebooks und interne Arbeitsdokumentation sind bewusst
nicht Bestandteil des oeffentlichen Projekts.

## Projektbeschreibung & Zweck

Das Projekt beantwortet eine fokussierte Planungsfrage:

> Wie viele Einheiten eines ausgewaehlten Artikels werden pro Tag im Zeitraum
> 1. Januar bis 31. Maerz 2014 in einer Guayas-Filiale erwartet?

Die App ist absichtlich keine generische Upload-und-Inferenz-Loesung,
sondern eine kompakte lokale Demand-Planning-Demo fuer genau eine final
ausgewaehlte Store-SKU-Kombination (`Store 24 / SKU 115894`).

### Projektkennzahlen

| Kategorie               | Wert                                  |
|-------------------------|---------------------------------------|
| Finales Modell          | `xgb_tuned`                           |
| Auswahlbasis            | `validation`                          |
| Finale App-Serie        | `Store 24 / SKU 115894`               |
| Forecast-Fenster        | `2014-01-01` bis `2014-03-31`         |
| App-Artefakt Zeilen     | `90`                                  |
| MLflow-Run-ID (final)   | `8d6d14626c1e4b89a56b14de744828bd`    |
| Lokaler Tracking-Store  | `mlruns/`                             |

Finale Validation-Metriken des Modells:

| Metrik                            | Wert     |
|-----------------------------------|----------|
| `validation_mae`                  | `2.4451` |
| `validation_rmse`                 | `6.5329` |
| `validation_smape`                | `1.0507` |
| `validation_bias_mean_error`      | `0.0895` |
| `validation_pred_actual_ratio`    | `1.0211` |

Metriken auf Serienebene der finalen App-Serie:

| Metrik              | Wert     |
|---------------------|----------|
| `MAE`               | `5.5318` |
| `RMSE`              | `7.4603` |
| `Bias`              | `0.0033` |
| `Pred/Actual Ratio` | `1.0002` |

## Voraussetzungen

- Python 3.10 oder neuer
- ca. 8 GB freier Arbeitsspeicher (fuer das vollstaendige Pipeline-Replay)
- ca. 10 GB freier Plattenplatz (Rohdaten, Feature-Artefakte, MLflow-Runs)
- Optional: Kaggle-Account zum Herunterladen der Rohdaten

Reine App-Nutzung (ohne Notebook-Pipeline) erfordert nur Python,
die in `requirements.txt` aufgefuehrten Bibliotheken sowie die committeten
App-Artefakte unter `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/`.

## Quickstart / Installation

1. Repository klonen:

   ```bash
   git clone <repository-url>
   cd Time_Series_Projekt
   ```

2. Abhaengigkeiten installieren:

   ```bash
   pip install -r requirements.txt
   ```

3. Streamlit-App starten:

   ```bash
   streamlit run app/main.py
   ```

Die App oeffnet im Browser unter `http://localhost:8501`.

## Grundlegende Nutzung

Die App stellt vier Bedienelemente bereit:

- **Serie**: Aktuell ist genau eine final ausgewaehlte Serie verfuegbar
  (`Store 24 / SKU 115894`).
- **N-Tages-Modus**: Auswahl des Forecast-Horizonts (`7`, `14`, `28` oder `90` Tage).
- **Startdatum / Enddatum**: Frei waehlbarer Bereich innerhalb des Forecast-Fensters
  vom `2014-01-01` bis `2014-03-31`.
- **CSV herunterladen**: Export der Tagesprognosen als CSV.

In der App werden ueber dem Forecast-Plot vier Live-Metriken (MAE, RMSE, Bias,
Pred/Actual Ratio) eingeblendet sowie ein Hinweis zur eventuell aktiven
Bias-Korrektur. Eine tabellarische Ansicht der Tagesprognosen steht
rechts neben dem Plot zur Verfuegung.

![Lokale Streamlit-App](screenshots/app_streamlit_final.png)

## Repository-Struktur

```text
Time_Series_Projekt/
├── app/                  # Streamlit-Anwendung
│   ├── main.py           # UI- und Steuerlogik
│   └── config.py         # Pfade, Konstanten, Default-Serie
├── data/
│   ├── data_utils.py     # Laden, Filtern, Aufbereiten des App-Artefakts
│   └── raw/              # Kaggle-Rohdaten (nicht committet)
├── model/
│   ├── forecast_experiments.py  # MLflow-Experiment-Logik (Kapitel 8)
│   ├── model_utils.py    # Bundle- und Metrik-Loader
│   ├── chapter8_model_configs.json
│   └── run_mlflow_experiments.py
├── notebooks/            # 10 Notebooks der reproduzierbaren Pipeline
│   ├── 01_data_foundation/
│   ├── 02_forecasting_modeling/
│   └── 03_evaluation_deployment/
├── artifacts/            # erzeugte Artefakte je Notebook
├── mlruns/               # lokaler MLflow-Tracking-Store
├── docs/                 # Projektdokumentation
├── screenshots/          # App-Screenshots
├── requirements.txt
└── README.md
```

## Pipeline reproduzieren

Falls die kleinen App-Artefakte nicht ausreichen oder die volle Pipeline
nachvollzogen werden soll, werden die Rohdaten benoetigt. Diese stammen aus
dem [Kaggle-Wettbewerb](https://www.kaggle.com/competitions/favorita-grocery-sales-forecasting/data)
und sind unter `data/raw/` abzulegen:

- `holidays_events.csv`
- `items.csv`
- `oil.csv`
- `stores.csv`
- `train.csv` (mehrere GB)
- `transactions.csv`

Anschliessend die Notebooks in genau dieser Reihenfolge ausfuehren:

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

## Weitere Dokumentation

Der fachliche Scope, die Modellwahl und die Deployment-Logik sind kompakt in
[docs/project_overview.md](docs/project_overview.md) zusammengefasst.

## Limitationen

- Die App ist absichtlich auf eine einzige finale Guayas-Serie zugeschnitten,
  nicht auf eine generische Multi-Series-Produktionsoberflaeche.
- Die Modellwahl ist validation-basiert. Der Testsplit bleibt als separater
  Holdout reserviert und wird nicht fuer die Candidate Selection genutzt.
- Es ist im aktuellen Abgabestand kein automatischer Retraining-Zyklus
  vorgesehen.

# Testerhandbuch

## Teststrategie

Das Projekt enthaelt im aktuellen Abgabestand **keine automatisierten Unit-
oder Integrationstests** in Form eines `tests/`-Verzeichnisses. Die
fachliche und technische Qualitaetssicherung erfolgt stattdessen ueber drei
Mechanismen:

1. **Notebook-zentrierte Validierungen**:
   Jedes Pipeline-Notebook fuehrt schrittweise Pruefungen aus
   (Zeilenzahlen, fehlende Werte, Verteilungsannahmen, Plausibilitaet der
   Splits) und schreibt strukturierte Summary-Artefakte (`*.json`, `*.csv`)
   in `artifacts/`. Diese Artefakte sind die fachliche Pruefspur.
2. **MLflow-Tracking**:
   Saemtliche Modellkandidaten werden mit Parametern, Metriken und
   Artefakten in `mlruns/` geloggt. Die finale Modellwahl wird in
   `artifacts/03_evaluation_deployment/09_evaluation_error_analysis/eval_summary.json`
   dokumentiert.
3. **Laufzeitvalidierungen in der App**:
   `data.data_utils.load_app_forecast_frame` prueft Pflichtspalten und
   verweigert das Laden von Artefakten mit unvollstaendigem Schema.

## Testumfang

Geprueft wird im Wesentlichen entlang von vier Ebenen:

- **Datenebene**:
  Schema, Zeilenzahlen, Spaltenanzahl, Wertebereiche, Nullquoten,
  Datumsbereich, Anzahl Serien.
- **Modellebene**:
  Validation- und Testmetriken, Bias, Pred/Actual Ratio,
  Underforecast-Anteil, Feature-Importance.
- **Deployment-Ebene**:
  Vollabdeckung des Forecast-Fensters, Anzahl Zeilen im App-Frame,
  Konsistenz der Modellwahl, Serienauswahlregeln.
- **App-Ebene**:
  Schema-Validierung beim Laden, Filterverhalten, Live-Metriken,
  Konsistenz mit den dokumentierten Statusflags.

## Uebersicht vorhandener Pruefstrukturen

| Pruefstruktur | Ort | Funktion |
|---------------|-----|----------|
| Clean-Summary | `artifacts/01_data_foundation/04_data_preparation/clean_summary.json` | dokumentiert Zeilen, Spalten, Datumsbereich, Anzahl Serien, Null- und Peak-Anteile |
| Feature-Summary | `artifacts/02_forecasting_modeling/05_feature_engineering/feature_summary.json` | dokumentiert Zeilen, Spaltenzahl und definierte Lag- und Rolling-Features |
| Split-Meta | `artifacts/02_forecasting_modeling/06_modeling_basis_split/splits/split_meta.json` | dokumentiert Featurelisten, Split-Grenzen und Datenshapes |
| Baseline-Metriken | `artifacts/02_forecasting_modeling/07_baselines_classical_ts/baseline_metrics.csv` | Werte fuer `naive_lag1` und `seasonal_naive_lag7` auf `valid` und `test` |
| Validation-Summaries | `artifacts/02_forecasting_modeling/08_ml_forecasting_model/validation_summary_*.json` | je Kandidat: MAE, RMSE, Bias, sMAPE, Pred/Actual Ratio, Underforecast-Pct |
| Vergleichsartefakte | `artifacts/02_forecasting_modeling/08_ml_forecasting_model/validation_comparison_model_candidates.{csv,json}` | tabellarischer Kandidatenvergleich |
| Eval-Summary | `artifacts/03_evaluation_deployment/09_evaluation_error_analysis/eval_summary.json` | finale Modellwahl, runner-up, beste klassische Baseline, Diagnostik |
| App-Metriken | `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/app_metrics_summary.json` | dokumentierte Validation- und App-Serie-Metriken |
| Open-Decisions | `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/open_decisions_for_app.json` | boolesche Statusflags der Abgabe |
| Schema-Check | `data.data_utils.load_app_forecast_frame` | wirft `ValueError`, wenn Pflichtspalten fehlen |
| App-UI-Pruefungen | `app/main.py` | leere Artefakte, ungueltige Datumsbereiche, fehlende Serien, fachliche Statusflags |

## Testfaelle

### T1 Datenscope nach Filterung

- **Was**: Der gefilterte Datensatz nach `02_scope_filtering.ipynb` enthaelt
  ausschliesslich Zeilen mit `state == "Guayas"`,
  `family in {"GROCERY I", "BEVERAGES", "CLEANING"}` und `date < 2014-04-01`.
- **Warum**: fachliche Scope-Eingrenzung darf an spaeteren Stellen nicht
  wieder durchbrochen werden.
- **Wie**: Notebook-Asserts und Zellausgaben sowie Inspektion der
  Artefakte `df_train.csv`, `df_stores.csv`, `df_items.csv`.

### T2 Konsistenz des bereinigten Datensatzes

- **Was**: Das `df_clean.parquet` weist `4.053.133` Zeilen, `36` Spalten und
  `11.497` Serien auf, Datumsbereich `2013-01-02` bis `2014-03-31`.
- **Warum**: Die Modellergebnisse sind nur reproduzierbar, wenn diese
  Eckdaten stabil sind.
- **Wie**: Vergleich mit `clean_summary.json`. Bei Aenderungen ist die
  weiterfuehrende Pipeline neu zu evaluieren.

### T3 Feature-Konsistenz

- **Was**: `df_features.parquet` enthaelt `4.053.133` Zeilen und `62`
  Spalten inklusive der vier definierten Lag-Features und vier
  Rolling-Features.
- **Warum**: Modelltraining setzt diese Featurelisten verbindlich voraus.
- **Wie**: Vergleich mit `feature_summary.json`. Die im Split definierten
  Featurelisten muessen mit dem Feature-Frame uebereinstimmen.

### T4 Korrekter zeitbasierter Split

- **Was**: `train` endet vor `valid_start`, `valid` endet vor `test_start`,
  `test` endet am `max_date`.
- **Warum**: Verhindert Leakage zwischen Trainings-, Validierungs- und
  Testdaten.
- **Wie**: Pruefe in `split_meta.json` die Grenzen und vergleiche mit den
  Datumsfeldern in den Parquets der Splits.

### T5 Baseline-Sanity

- **Was**: `naive_lag1` und `seasonal_naive_lag7` produzieren auf `valid`
  ein MAE im Bereich der dokumentierten Werte (z. B. `naive_lag1 = 2.975`).
- **Warum**: Sicherstellung, dass die ML-Modelle den klassischen Baselines
  ueberlegen sind.
- **Wie**: Vergleich der `baseline_metrics.csv` mit den Validation-Summaries
  von `xgb_baseline` und `xgb_tuned`.

### T6 Kandidaten-Vergleich

- **Was**: `xgb_tuned` hat den niedrigsten `validation_mae` und niedrigsten
  `validation_smape` unter den Kapitel-8-Kandidaten.
- **Warum**: Die finale Modellwahl muss konsistent ueber alle Artefakte
  abgebildet sein.
- **Wie**: Pruefe
  `validation_comparison_model_candidates.csv` und
  `eval_summary.json`. Die Datei `eval_summary.json` benennt
  `xgb_tuned` als `selected_model`.

### T7 MLflow-Run vorhanden

- **Was**: In `mlruns/` existiert ein Run mit der ID
  `8d6d14626c1e4b89a56b14de744828bd` im Experiment
  `favorita_time_series_forecasting`.
- **Warum**: Die finale Modellwahl referenziert diese Run-ID.
- **Wie**: `mlflow ui` starten und die Run-ID einsehen, oder direkt das
  Dateisystem unter `mlruns/<exp>/<run>` inspizieren.

### T8 Deployment-Artefakt-Schema

- **Was**: `app_forecast_frame.parquet` enthaelt die Pflichtspalten
  `date`, `store_nbr`, `item_nbr`, `y_pred`.
- **Warum**: Andernfalls verweigert die App das Laden.
- **Wie**: `data.data_utils.load_app_forecast_frame` aufrufen oder die
  Datei mit pandas einlesen und Spalten inspizieren.

### T9 Vollabdeckung Q1 2014

- **Was**: Das App-Frame deckt jeden Tag im Zeitraum `2014-01-01` bis
  `2014-03-31` ab. Erwartete Zeilen: `90`.
- **Warum**: Zentrales fachliches Versprechen der App.
- **Wie**: Pruefe `app_metrics_summary.json` (`app_frame_rows == 90`).

### T10 Konsistenz `open_decisions_for_app.json`

- **Was**: Alle Schluessel im Erwartungsobjekt
  `DECISION_EXPECTATIONS` (`app/main.py`) entsprechen den Werten in
  `open_decisions_for_app.json`.
- **Warum**: Die App blendet bei Abweichung fachliche Hinweise ein.
- **Wie**: Beide Dateien per Sichtpruefung oder einem kleinen Script
  vergleichen.

### T11 App-Filterverhalten

- **Was**: Auswahl von `Serie`, `N-Tages-Modus`, `Startdatum` und
  `Enddatum` filtert das Plot- und Tabellen-Frame korrekt.
- **Warum**: Kernfunktion der App.
- **Wie**: Manueller Smoke-Test im Browser. Alle Selectboxen und
  Date-Inputs durchschalten, plausibles Verhalten von Plot und Tabelle
  pruefen.

### T12 Live-Metriken

- **Was**: MAE, RMSE, Bias und Pred/Actual Ratio in der App entsprechen
  den dokumentierten Serienkennzahlen, wenn man das gesamte
  Forecast-Fenster auswaehlt.
- **Warum**: Korrektheit der Berechnung in der App.
- **Wie**: In der App `Startdatum = 2014-01-01` und
  `Enddatum = 2014-03-31` setzen. Werte mit
  `app_metrics_summary.json` vergleichen.

### T13 CSV-Download

- **Was**: Die heruntergeladene CSV enthaelt die aktuell sichtbaren
  Tagesprognosen mit allen erwarteten Spalten.
- **Warum**: Schnittstellen-Kontrakt der App nach aussen.
- **Wie**: Manueller Klick auf `CSV herunterladen`. Datei oeffnen und
  Spalten/Anzahl Zeilen vergleichen.

### T14 Ungueltiger Datumsbereich

- **Was**: Bei `Startdatum > Enddatum` zeigt die App einen Warnhinweis und
  rendert kein Plot.
- **Warum**: Schutz vor irrefuehrenden Visualisierungen.
- **Wie**: In der App das Enddatum vor das Startdatum legen.

### T15 Fehlendes App-Artefakt

- **Was**: Bei fehlendem `app_forecast_frame.parquet` zeigt die App eine
  Fehlermeldung mit Pfadinformation an.
- **Warum**: Klarer Fehlerfall fuer den Anwender.
- **Wie**: `app_forecast_frame.parquet` temporaer umbenennen und die App
  neu starten. Erwartet ist die Fehlermeldung `Kein app-taugliches
  Forecast-Artefakt gefunden.`

## Anleitung zum Ausfuehren der Tests

### Vollstaendige Pipeline pruefen

```bash
pip install -r requirements.txt
jupyter notebook
```

Anschliessend die zehn Notebooks in fester Reihenfolge ausfuehren (siehe
README). Pro Notebook werden die wichtigen Pruefwerte als Zellausgabe und
als JSON-Artefakt geschrieben.

### Modellexperimente ueber die CLI ausfuehren

```bash
python model/run_mlflow_experiments.py
```

Erzeugt MLflow-Runs unter `mlruns/` und Vergleichsartefakte unter
`artifacts/02_forecasting_modeling/08_ml_forecasting_model/`. Die Ausgabe
listet die Vergleichstabelle direkt in der Konsole.

### MLflow-UI starten

```bash
mlflow ui --backend-store-uri mlruns/
```

Anschliessend `http://localhost:5000` im Browser oeffnen.

### App-Smoke-Test

```bash
streamlit run app/main.py
```

Anschliessend Bedienelemente in folgender Reihenfolge pruefen:

1. Default-Auswahl laedt sichtbar.
2. `N-Tages-Modus` durchschalten: Plot und Tabelle aktualisieren sich.
3. Datumsfenster auf `2014-01-01` bis `2014-03-31` setzen: Live-Metriken
   stimmen mit `app_metrics_summary.json` ueberein.
4. CSV-Download durchfuehren und Inhalt pruefen.

### Schema-Validierung manuell

```python
from pathlib import Path
from data.data_utils import load_app_forecast_frame

frame = load_app_forecast_frame(
    Path("artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/app_forecast_frame.parquet")
)
print(frame.columns.tolist())
print(frame.shape)
```

Erwartet ist ein DataFrame mit den Pflichtspalten und 90 Zeilen.

## Testumgebung

- **Betriebssystem**: lokale Entwicklungsumgebung (Windows 11, macOS oder
  Linux). Pfadlogik ist `pathlib`-basiert und plattformneutral.
- **Python**: 3.10 oder neuer.
- **Browser**: aktueller Chrome, Firefox oder Edge.
- **Speicher**: ca. 8 GB Arbeitsspeicher fuer die vollstaendige Pipeline.

## Testdaten

- Vollstaendige Pipeline: die Kaggle-Rohdaten gemaess
  [Schnittstellen-Dokumentation](schnittstellen-dokumentation.md).
- Reine App-Pruefung: die kleinen, gegen `.gitignore` explizit zugelassenen
  Artefakte unter
  `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/`
  und `artifacts/03_evaluation_deployment/09_evaluation_error_analysis/`.

## Bekannte Luecken in der Testabdeckung

- Es existieren **keine automatisierten Tests** (pytest, unittest) fuer die
  Funktionen in `data/data_utils.py`, `model/model_utils.py` oder
  `model/forecast_experiments.py`.
- Es gibt keine automatisierte Integrationspruefung, dass alle Artefakte
  paarweise konsistent sind (z. B. zwischen `split_meta.json` und dem
  `final_model_bundle.joblib`).
- Die Streamlit-App ist nicht automatisiert UI-getestet (z. B. mit
  Playwright oder Streamlit-Testing); die Pruefung erfolgt manuell.
- Die LSTM-Pipeline ist nicht in einem reduzierten Sample-Modus testbar
  und benoetigt eine vollstaendige TensorFlow-Installation; CPU-only
  funktioniert, ist aber langsam.
- Die Bias-Korrektur (`calibration_factor`) ist optional und nicht in
  einem dedizierten Pruefszenario abgesichert.
- Drift- oder Distribution-Monitoring der Produktivdaten ist nicht
  vorhanden.

## Verweise

- Schnittstellen und Datenformate: siehe
  [schnittstellen-dokumentation.md](schnittstellen-dokumentation.md).
- Betrieb der App und Pipeline: siehe
  [betriebshandbuch.md](betriebshandbuch.md).
- Begruendung der Modellwahl: siehe
  [technisches-konzept.md](technisches-konzept.md).

# Schnittstellendokumentation

## Eingaben und Übergabedateien

| Datei oder Dateigruppe | Schlüssel oder Inhalt | Verwendung |
|---|---|---|
| `train.csv` | `date`, `store_nbr`, `item_nbr`, `unit_sales` | Absatzbeobachtungen je Tag, Filiale und Artikel |
| `items.csv` und `stores.csv` | Stammdaten je `item_nbr` bzw. `store_nbr` | Zuordnung von Produktfamilie, Filialregion und weiteren Merkmalen |
| `transactions.csv`, `oil.csv`, `holidays_events.csv` | Transaktionen je Filiale und Tag, Ölpreis je Tag, Kalendereinträge je Datum | Zeitlich zugeordnete Kontextdaten |
| `df_clean.parquet` → `df_features.parquet` | Bereinigtes Tagespanel → Panel mit Modellmerkmalen | Übergabe von der Aufbereitung an die Modellierung |
| `splits/` | `train.parquet`, `valid.parquet`, `test.parquet` und `split_meta.json` mit Merkmalen und Zeitgrenzen | Eingabe des Trainingslaufs |
| `validation_predictions_<modell>.parquet` und `validation_comparison_model_candidates.csv` | Vorhersagen je Beobachtung und Vergleich je Modelllauf | Eingabe der Fehleranalyse |

Rohdatenquelle und Ablageort sind im [README](../README.md#daten-und-reproduktion) verlinkt. Die Zwischendateien entstehen beim Ausführen der Pipeline.

## Dateien für Auswertung und Demo

Die [Evaluationszusammenfassung](../artifacts/03_evaluation_deployment/09_evaluation_error_analysis/eval_summary.json) identifiziert den ausgewählten Lauf, den Zweitplatzierten und die beste klassische Vergleichsregel. Die [App-Artefakte](../artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/) enthalten die folgenden Dateien:

| Datei | Inhalt und Verwendung |
|---|---|
| `app_forecast_frame.parquet` | Pro Tag und Serie eine Zeile. Pflichtfelder sind `date` (Datum), `store_nbr` und `item_nbr` (Kennungen) sowie `y_pred` (prognostizierte Einheiten). Optionale Felder sind `unit_sales`, `forecast_horizon_days`, `y_pred_raw` und `calibration_factor`. |
| `app_metrics_summary.json` | Modellkennung, Auswahlbasis, ausgewählte Serie, Fenstergrenzen, Anzahl der Tage sowie Validierungs- und Serienkennzahlen. Die App berechnet die angezeigten Fehlermaße aus dem aktuell gefilterten Frame. |
| `open_decisions_for_app.json` | Boolesche Merkmale zur Serienauswahl, zeitlichen Abdeckung und Modellentscheidung. Abweichungen von den erwarteten Werten lösen Hinweise aus. |
| `final_model_bundle.joblib` | Enthält unter anderem die trainierte Pipeline, `feature_cols_model` in der erwarteten Reihenfolge und Informationen zu Zielvariable und Training. Dient der erneuten Inferenz. |

## Python und Export

- [`data.data_utils`](../data/data_utils.py) liest Parquet, CSV oder JSON. Der Loader wandelt `date` in Datumswerte um, entfernt Zeilen mit unlesbarem Datum und sortiert nach Filiale, Artikel und Datum. Bei fehlender Datei liefert er einen leeren Frame, bei fehlenden Pflichtspalten einen `ValueError`. Die Zeitfensterfilter schließen beide Datumsgrenzen ein.
- [`model.model_utils`](../model/model_utils.py) lädt Bundle und JSON-Metadaten. `predict_frame` prüft die erwarteten Merkmale und ergänzt den Eingabeframe um `y_pred`. Fehlende Modellspalten führen zu einem `ValueError`.
- [`model.forecast_experiments`](../model/forecast_experiments.py) lädt Splits mit optionalem Testanteil, verarbeitet die Modellkonfiguration und stellt Trainingsfunktionen sowie den Ergebnisvergleich bereit. Der [CLI-Einstieg](../model/run_mlflow_experiments.py) verwendet dieselben Funktionen.
- `build_download_frame` schreibt die gefilterten Zeilen in dieser Spaltenfolge: `date` (`YYYY-MM-DD`), `store_nbr`, `item_nbr`, die vorhandenen optionalen Felder in der oben genannten Reihenfolge und zuletzt `y_pred`. Die App liefert `text/csv` unter dem Namen `forecast_store_<store>_item_<item>.csv`.

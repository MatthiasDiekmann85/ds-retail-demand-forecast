# Projektentscheidungen und Data Cleaning

Stand: 2026-05-01

## Ziel und Scope

Das Projekt erstellt eine lokal lauffaehige Forecast-Pipeline fuer Retail
Demand Planning in Guayas. Die finale App beantwortet eine fokussierte Frage:
Wie viele Einheiten eines ausgewaehlten Artikels werden pro Tag in Q1 2014 in
einer Guayas-Filiale erwartet?

Die Rohdaten stammen aus der Kaggle Competition
[`Corporacion Favorita Grocery Sales Forecasting`](https://www.kaggle.com/competitions/favorita-grocery-sales-forecasting/data).

Der Projektscope wurde bewusst eingegrenzt:

- Region: nur Stores im Bundesstaat `Guayas`
- Produktfamilien: `GROCERY I`, `BEVERAGES`, `CLEANING`
- Zeitraum: Daten bis einschliesslich `2014-03-31`
- Granularitaet: `date`, `store_nbr`, `item_nbr`
- Zielvariable: taegliche `unit_sales`

Nach der finalen Datenaufbereitung umfasst der Arbeitsdatensatz
`4,053,133` Zeilen, `36` Spalten und `11,497` Store-Item-Serien im Zeitraum
`2013-01-02` bis `2014-03-31`.

## Data-Cleaning-Entscheidungen

- Die Rohdaten werden lokal aus `data/raw/` geladen und kapitelweise in
  reproduzierbare Zwischenartefakte unter `artifacts/` geschrieben.
- Der Datenumfang wird frueh auf Guayas und die drei ausgewaehlten
  Produktfamilien begrenzt, um Modellierung, Evaluation und App fachlich
  konsistent zu halten.
- Negative oder nicht plausible Absatzwerte werden vor Feature Engineering und
  Prognose auf nicht-negative Werte begrenzt, damit Returns oder Datenartefakte
  keine negativen Demand-Forecasts erzeugen.
- Fehlende Kalendertage werden je Serie explizit beruecksichtigt; dadurch sind
  Nullverkaufstage im Modell enthalten. Der finale Clean-Datensatz hat eine
  Nullanteilsquote von ca. `32.22 %`.
- Ausreisser- bzw. Peak-Tage werden markiert, aber nicht pauschal entfernt,
  damit echte Nachfrage-Peaks als Signal erhalten bleiben. Die Peak-Flag-Quote
  liegt bei ca. `0.18 %`.
- Holiday- und Event-Informationen werden als Kalenderfeatures uebernommen,
  unter anderem `is_holiday_any`, `is_event_any`, `holiday_type_primary`,
  `holiday_row_count` und `holiday_transferred_any`.
- Oil-Daten wurden technisch sauber als imputierte Tagesreihe mit
  Missing-Flag integriert, wegen hoher urspruenglicher Missingness und
  schwachem sichtbarem Zusammenhang aber nicht als zentrales finales
  Modellfeature priorisiert.
- `onpromotion` und `perishable` liefern im gewaehlten Scope keinen
  belastbaren Zusatznutzen und werden nicht als entscheidende Treiber genutzt.

## Feature Engineering

Aus dem bereinigten Panel werden Zeit-, Kalender- und Serienfeatures erzeugt:

- Zeitfeatures: Jahr, Quartal, Monat, Kalenderwoche, Tag, Wochentag,
  Jahrestag, Wochenende, Monatsanfang und Monatsende
- Zyklische Features: Sinus/Cosinus fuer Wochentag und Monat
- Lag-Features: `lag_1`, `lag_7`, `lag_14`, `lag_28`
- Rolling-Features: `rolling_mean_7`, `rolling_mean_14`, `rolling_std_7`,
  `rolling_max_14`
- Kontextfeatures: Store-, Item-, Familien-, Cluster- und Holiday-Merkmale

Das finale Feature-Artefakt enthaelt `4,053,133` Zeilen und `62` Spalten.

## Modellierung und Evaluation

Die Daten werden zeitbasiert geteilt:

- Training: `3,156,623` Zeilen
- Validation ab `2014-02-04`: `296,227` Zeilen
- Test ab `2014-03-04`: `281,125` Zeilen

Die finale Modellwahl erfolgt validation-basiert, weil der Testsplit nicht fuer
die Candidate Selection genutzt wird. Der Testzeitraum bleibt dadurch als
separater Holdout fuer eine finale, unverzerrte Bewertung reserviert.

Verglichene Modellkandidaten:

- klassische Baselines, u. a. `naive_lag1`
- `xgb_baseline`
- `xgb_tuned`
- `lstm_baseline`

Final gewaehlt wurde `xgb_tuned`, weil es die beste Kombination aus
`validation_mae` und `validation_smape` liefert:

- `validation_mae`: `2.4451`
- `validation_rmse`: `6.5329`
- `validation_smape`: `1.0507`
- `validation_bias_mean_error`: `0.0895`
- `validation_pred_actual_ratio`: `1.0211`

## Deployment-Entscheidungen

Die Streamlit-App ist bewusst keine generische Upload- oder Multi-Series-App.
Sie ist eine fokussierte lokale Demo fuer eine final gepruefte Guayas-Serie.

Finale App-Serie:

- Store: `24`
- SKU: `115894`
- Forecast-Fenster: `2014-01-01` bis `2014-03-31`
- App-Zeilen: `90`

Die Serie wurde nur dann als App-Kandidat akzeptiert, wenn sie den gesamten
Q1-2014-Zeitraum abdeckt und mindestens `1000` verkaufte Einheiten im
Zielzeitraum enthaelt. Die finale Auswahl erfolgte ueber eine Kombination aus
Kalibrierungsabweichung (`Pred/Actual Ratio`) und `MAE`.

App-Metriken fuer die finale Serie:

- `MAE`: `5.5318`
- `RMSE`: `7.4603`
- `Bias`: `0.0033`
- `Pred/Actual Ratio`: `1.0002`

## Wichtige Artefakte

Finale lokale Artefakte:

- `artifacts/01_data_foundation/04_data_preparation/df_clean.parquet`
- `artifacts/02_forecasting_modeling/05_feature_engineering/df_features.parquet`
- `artifacts/02_forecasting_modeling/06_modeling_basis_split/splits/`
- `artifacts/03_evaluation_deployment/09_evaluation_error_analysis/eval_summary.json`
- `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/app_forecast_frame.parquet`
- `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/app_metrics_summary.json`
- `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/final_model_bundle.joblib`
- `screenshots/app_streamlit_final.png`

Hinweis fuer GitHub: Die kleinen finalen App-Artefakte sind durch die aktuelle
`.gitignore` gezielt commitfaehig. Grosse Rohdaten, Zwischenartefakte und
MLflow-Runs bleiben bewusst ausgeschlossen.

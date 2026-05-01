# Streamlit Deployment Notes

Die produktive App-Logik liegt in:
- app/main.py
- app/config.py
- data/data_utils.py
- model/model_utils.py

Die finalen Deployment-Artefakte dieses Kapitels sind:
- artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/app_forecast_frame.parquet
- artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/app_metrics_summary.json
- artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/final_model_bundle.joblib
- artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/open_decisions_for_app.json
- artifacts/03_evaluation_deployment/09_evaluation_error_analysis/eval_summary.json

Final festgelegte App-Serie:
- Store 24 / SKU 115894

Fachliche Auswahlregel:
- nur Serien mit Vollabdeckung 2014-01-01 bis 2014-03-31
- nur Serien mit mindestens 1000 Einheiten Gesamtumsatz im Zeitraum
- Auswahl ueber minimale Kombination aus Kalibrierungsabweichung (`Pred/Actual Ratio`) und MAE

Wichtige Hinweise:
- Das finale Modell ist in Kapitel 9 validation-basiert als `xgb_tuned` ausgewaehlt.
- Die App-Artefakte verwenden genau dieses Modellbundle.
- Der Forecast-Zeitraum Januar bis Maerz 2014 ist fuer die finale Serie technisch voll abgedeckt.

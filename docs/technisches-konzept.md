# Technisches Konzept

## Vorhersagemerkmale

Die [Merkmalsbildung](../notebooks/02_forecasting_modeling/05_feature_engineering.ipynb) ordnet die bereinigten Tageswerte innerhalb jeder Filial-Artikel-Reihe zeitlich. Absatzwerte mit 1, 7, 14 und 28 Tagen Abstand bilden kurzfristige Persistenz und Wochenmuster ab. Gleitende Mittelwerte über 7 und 14 Tage, die Standardabweichung über 7 Tage und das Maximum über 14 Tage verwenden eine um einen Tag verschobene Reihe. Der Absatz des Zieltags geht somit in diese Merkmale nicht ein.

Kalendermerkmale ergänzen die Absatzhistorie. Sinus und Kosinus bilden die Nachbarschaft zwischen Sonntag und Montag sowie Dezember und Januar ab. Im tabellarischen Modell werden fehlende numerische Werte über den Median, kategoriale Werte über die häufigste Kategorie ergänzt. Der One-Hot-Encoder toleriert neue Kategorien bei der Vorhersage. Die numerisch gespeicherten Kennungen `class` und `cluster` werden als Kategorien behandelt.

## Zeitliche Validierung und Modellwahl

Das Training endet am 3. Februar 2014. Der Validierungszeitraum reicht vom 4. Februar bis zum 3. März. Die verbleibenden Tage bis zum 31. März bilden den Testabschnitt. Die Auswahl der Modellvariante beruht auf der Validierung. [Zeitliche Teilung im Notebook](../notebooks/02_forecasting_modeling/06_modeling_basis_split.ipynb)

Die Vergleichsregeln verwenden den Absatz vom Vortag beziehungsweise vom gleichen Wochentag der Vorwoche. Zwei XGBoost-Varianten und eine LSTM-Variante werden gegen diese Referenzen eingeordnet. Die Variante `xgb_tuned` erzielt den kleinsten mittleren absoluten Fehler und die kleinste sMAPE unter den Modellkandidaten. Beim RMSE liegt die XGBoost-Basisvariante knapp vorn. Die Wahl hängt also davon ab, wie stark große Einzelfehler gewichtet werden. [Kandidaten und Hyperparameter](../model/chapter8_model_configs.json) · [Validierungsergebnisse](../artifacts/03_evaluation_deployment/09_evaluation_error_analysis/eval_summary.json)

## Auswahl der Demoreihe

Für die Darstellung kommen Reihen mit vollständiger Tagesabdeckung im ersten Quartal 2014 und mindestens 1.000 verkauften Einheiten im Quartal infrage. Das Auswahlverfahren ordnet sie nach `MAE + 1000 × |Prognosesumme / Istsumme − 1|`, aufsteigend. Bei gleichem Wert entscheidet zunächst der kleinere MAE, danach die höhere Absatzsumme. Dadurch bevorzugt die Demo eine Reihe mit geringem Tagesfehler und einer insgesamt gut getroffenen Verkaufsmenge. Das ist bei der Interpretation der Serienkennzahlen zu berücksichtigen. [Auswahl und Berechnung im Notebook](../notebooks/03_evaluation_deployment/10_streamlit_readiness_deployment.ipynb)

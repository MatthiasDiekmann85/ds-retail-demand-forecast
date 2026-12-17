# Retail Demand Forecast

Wie viele Einheiten eines Artikels verkauft eine Filiale morgen? Für Filiale 24 in der ecuadorianischen Provinz Guayas vergleiche ich die Tagesprognosen für Artikel 115894 mit dem tatsächlichen Absatz. Vom 1. Januar bis zum 31. März 2014 lag die Prognose für diesen Artikel im Mittel um **5,53 Einheiten pro Tag** daneben. Über alle 90 Tage entsprach die prognostizierte Menge dem **1,0002-Fachen** der verkauften Menge. Über- und Unterschätzungen an einzelnen Tagen gleichen sich in der Summe also weitgehend aus.

![Streamlit-Demo mit Tagesabsatz, Prognose und Fehlermaßen für Filiale 24 und Artikel 115894](screenshots/app_streamlit_final.png)

## Was das Ergebnis aussagt

Für die Modellwahl habe ich die Verfahren auf einem gemeinsamen Validierungszeitraum verglichen. Das abgestimmte XGBoost-Modell erreichte **2,45 Einheiten mittleren absoluten Fehler**, die Prognose mit dem Absatz des Vortags **2,98**. Die oben gezeigten 5,53 Einheiten beziehen sich auf die eigens ausgewählte Artikel-Filial-Reihe. Sie beschreiben die Genauigkeit dieser Demo. Für eine Bestellentscheidung bei anderen Artikeln wären deren eigene Fehlerverteilungen relevant.

[Modellvergleich im Notebook](notebooks/03_evaluation_deployment/09_evaluation_error_analysis.ipynb) · [Gespeicherte Validierungsergebnisse](artifacts/03_evaluation_deployment/09_evaluation_error_analysis/eval_summary.json) · [Kennzahlen der gezeigten Reihe](artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/app_metrics_summary.json)

## Daten und Reproduktion

Die lokale Streamlit-Demo verwendet die mitgelieferten Tagesergebnisse. Für eine Wiederholung der Analyse die sechs Originaldateien `train.csv`, `items.csv`, `stores.csv`, `transactions.csv`, `holidays_events.csv` und `oil.csv` von Kaggle beziehen und im Projekt unter `data/raw/` ablegen. [Originaldaten bei Kaggle](https://www.kaggle.com/competitions/favorita-grocery-sales-forecasting/data)

[Demo lokal starten](docs/betriebshandbuch.md#demo-lokal-starten) · [Analyse reproduzieren](docs/betriebshandbuch.md#pipeline-reproduzieren)

### Python-Umgebung

Im Projektordner installiert `uv python install 3.12.13` den Interpreter. `uv sync --locked` erstellt die Projektumgebung mit den festgelegten Paketversionen. Anschließend startet `uv run --locked streamlit run app/main.py` die [Demo](docs/betriebshandbuch.md#demo-lokal-starten). Die direkten Paketversionen stehen in [pyproject.toml](pyproject.toml), die vollständige Auflösung in [uv.lock](uv.lock).

## Weitere Dokumentation

| Frage | Dokument |
|---|---|
| Welche Entscheidung soll die Prognose unterstützen? | [Fachkonzept](docs/fachkonzept.md) |
| Wie wurden Retouren, fehlende Tage und Absatzspitzen behandelt? | [Bereinigungsentscheidungen](docs/PROJECT_DECISIONS_DATA_CLEANING.md) |
| Wie wurden Merkmale gebildet, Modelle verglichen und die Demoreihe gewählt? | [Technisches Konzept](docs/technisches-konzept.md) |
| Wie hängen Notebooks, Training und App zusammen? | [Architektur](docs/architekturhandbuch.md) |
| Welche Dateien, Spalten und Funktionen verbinden die Komponenten? | [Schnittstellen](docs/schnittstellen-dokumentation.md) |
| Wie starte ich die Demo oder wiederhole die Pipeline? | [Betriebshandbuch](docs/betriebshandbuch.md) |
| Woran erkenne ich, dass Daten, Modellwahl und Anzeige stimmen? | [Testerhandbuch](docs/testerhandbuch.md) |

# Betriebshandbuch

## Demo lokal starten

Die kleine Ergebnistabelle und die Metadaten liegen im Repository. Mit diesen Dateien lässt sich die Demo unabhängig von den großen Trainingsdaten starten.

1. Repository beziehen und in den Projektordner wechseln.

   ~~~bash
   git clone https://github.com/MatthiasDiekmann85/ds-retail-demand-forecast.git
   cd ds-retail-demand-forecast
   ~~~

2. Python in der gemeinsamen uv-Ablage installieren und die Projektumgebung aus der Lockdatei erstellen.

   ~~~bash
   uv python install 3.12.13
   uv sync --locked
   ~~~

3. Die Demo im Projektordner starten.

   ~~~bash
   uv run --locked streamlit run app/main.py
   ~~~

Die lokale Adresse ist üblicherweise `http://localhost:8501`. Mit `Strg+C` im Terminal endet der Server. Falls der Port belegt ist, beim Start `--server.port 8600` anhängen.

## Pipeline reproduzieren

Für die vollständige Analyse die [sechs Kaggle-Dateien](../README.md#daten-und-reproduktion) unter `data/raw/` ablegen. Die Notebooks benötigen zusätzlich eine Jupyter-Umgebung mit demselben Python-Interpreter. Die ersten acht Notebooks leiten die Projektwurzel vom Arbeitsverzeichnis des Kernels ab. Sie erwarten, dass der Kernel im jeweiligen Notebook-Ordner startet.

| Reihenfolge | Ordner | Schritte |
|---|---|---|
| 01–04 | [Datengrundlage](../notebooks/01_data_foundation/) | Import → Auswahl von Filialen und Produkten → explorative Analyse → Aufbereitung |
| 05–08 | [Modellierung](../notebooks/02_forecasting_modeling/) | Merkmale berechnen → Zeitabschnitte trennen → Baselines auswerten → Modellkandidaten trainieren |
| 09–10 | [Ergebnis und Bereitstellung](../notebooks/03_evaluation_deployment/) | Fehleranalyse und Modellwahl → App-Artefakte für die Beispielreihe erzeugen |

Die Notebooks in numerischer Reihenfolge vollständig ausführen. `artifacts/` enthält die Ergebnisse der einzelnen Schritte, `mlruns/` die lokalen Experimente. Allein `train.csv` umfasst mehrere GB. Für einen vollständigen Lauf kommen der Platz für die Parquet-Dateien und die Modellartefakte sowie der Arbeitsspeicher für die DataFrames hinzu.

Nach Erzeugung der Splits lassen sich die Kandidaten auch aus der Projektwurzel trainieren:

~~~bash
uv run --locked python model/run_mlflow_experiments.py
~~~

Die Läufe können anschließend mit `uv run --locked mlflow ui --backend-store-uri mlruns/` eingesehen werden. Bei einem neuen Training ändern sich die Run-IDs. Für die spätere Zuordnung die Laufdaten zusammen mit der zugehörigen Evaluationsdatei aufbewahren.

## Fehler eingrenzen

| Symptom | Erste Prüfung |
|---|---|
| Python findet Streamlit nicht | Im Projektordner `uv sync --locked` ausführen und die Demo mit dem Startbefehl aus Schritt 3 öffnen. |
| Kein Forecast-Artefakt gefunden | Den in der App angezeigten Pfad mit [`app/config.py`](../app/config.py) und den mitgelieferten Artefakten vergleichen. Bei einem eigenen Lauf die Ausgabe von Notebook 10 prüfen. |
| `ValueError` wegen fehlender Spalten | Den Dateikopf mit dem [Frame-Schema](schnittstellen-dokumentation.md#dateien-für-auswertung-und-demo) vergleichen. |
| Ein Notebook findet Eingabedateien nicht | Arbeitsverzeichnis des Kernels, Ablage der Rohdaten und Ausgabe des vorigen Schritts prüfen. |
| MLflow zeigt keine Läufe | Das UI aus dem Projektordner mit dem oben angegebenen lokalen Tracking-Verzeichnis starten. |
| Die Anzeige enthält frühere Ergebnisse | Pfad und Änderungszeit der Artefakte prüfen, anschließend die App neu starten. |

Die [Prüffälle](testerhandbuch.md) beschreiben die erwarteten Ergebnisse für einen Vergleich mit dem gespeicherten Stand.

# Betriebshandbuch

Dieses Dokument beschreibt Installation, Konfiguration, Betrieb,
Monitoring, Fehlerbehandlung und Wartung der lokalen
Retail-Demand-Forecast-Pipeline und der zugehoerigen Streamlit-App.

## Systemvoraussetzungen

### Hardware

| Komponente | Mindestens | Empfohlen |
|------------|------------|-----------|
| CPU | 4 Kerne | 8 Kerne |
| RAM | 8 GB | 16 GB |
| Festplatte | 10 GB frei | 30 GB frei (inkl. Rohdaten und MLflow-Runs) |
| GPU | nicht erforderlich | optional fuer schnelleres LSTM-Training |

### Software

- Betriebssystem: Windows 10/11, macOS 12+ oder eine aktuelle
  Linux-Distribution
- Python 3.10 oder neuer (inkl. `pip`)
- Browser: aktueller Chrome, Firefox oder Edge
- Optional: Jupyter (z. B. ueber `pip install jupyter`) fuer die
  Notebook-Pipeline
- Optional: `mlflow ui` fuer die Inspektion der Experimente

### Netzwerk

- Internetzugang nur einmalig fuer:
  - das Herunterladen der Kaggle-Rohdaten
  - die Installation der Python-Abhaengigkeiten
- Laufzeitbetrieb der App und Pipeline ist **offline-faehig**.

## Installationsanleitung (Schritt fuer Schritt)

### Schritt 1: Repository beziehen

```bash
git clone https://github.com/MatthiasDiekmann85/ds-retail-demand-forecast.git
cd ds-retail-demand-forecast
```

### Schritt 2: Virtuelle Umgebung anlegen (empfohlen)

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# Linux / macOS
source .venv/bin/activate
```

### Schritt 3: Abhaengigkeiten installieren

```bash
pip install -r requirements.txt
```

### Schritt 4: Rohdaten beziehen (optional)

Nur erforderlich, wenn die vollstaendige Pipeline reproduziert werden soll.

1. Kaggle-Konto anlegen und Wettbewerbsbedingungen akzeptieren auf:
   <https://www.kaggle.com/competitions/favorita-grocery-sales-forecasting/data>
2. Die folgenden Dateien herunterladen und in `data/raw/` ablegen:
   - `holidays_events.csv`
   - `items.csv`
   - `oil.csv`
   - `stores.csv`
   - `train.csv`
   - `transactions.csv`

### Schritt 5: App-Artefakte pruefen

Die kleinen finalen Artefakte unter
`artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/`
und
`artifacts/03_evaluation_deployment/09_evaluation_error_analysis/`
sollten vorhanden sein. Falls sie fehlen, muss zuerst die
Notebook-Pipeline (Kapitel 1 bis 10) ausgefuehrt werden.

### Schritt 6: App starten

```bash
streamlit run app/main.py
```

Anschliessend `http://localhost:8501` im Browser oeffnen.

## Konfiguration

### Konfigurationsdatei `app/config.py`

Zentrale, codebasierte Konfiguration der App:

| Konstante | Beschreibung |
|-----------|--------------|
| `ROOT_DIR` | Wurzelverzeichnis des Projekts |
| `ARTIFACTS_DIR` | `artifacts/` |
| `DEPLOYMENT_ARTIFACTS` | `artifacts/03_evaluation_deployment` |
| `APP_DATA_PATH` | `app_forecast_frame.parquet` |
| `APP_METRICS_PATH` | `app_metrics_summary.json` |
| `OPEN_DECISIONS_PATH` | `open_decisions_for_app.json` |
| `MODEL_BUNDLE_PATH` | `final_model_bundle.joblib` |
| `APP_TITLE` | `Retail Demand Forecast` |
| `APP_SUBTITLE` | `Demand Planning Demo for Guayas` |
| `FORECAST_WINDOW_START` | `2014-01-01` |
| `FORECAST_WINDOW_END` | `2014-03-31` |
| `ALLOWED_HORIZONS` | `(7, 14, 28, 90)` |
| `DEFAULT_SERIES` | `{"store_nbr": 24, "item_nbr": 115894}` |
| `PREFERRED_SERIES_CANDIDATES` | Liste bevorzugter Serien fuer die UI |
| `OPEN_DECISIONS` | Default-Erwartungen der Statusflags |

Aenderungen an diesen Werten erfordern einen App-Neustart.

### Modellkonfiguration `model/chapter8_model_configs.json`

Definiert die Kapitel-8-Kandidaten und ihre Hyperparameter
(`xgb_baseline`, `xgb_tuned`, `lstm_baseline`). Aenderungen werden beim
naechsten Lauf von `model/run_mlflow_experiments.py` wirksam.

### MLflow-Konfiguration

- Tracking-URI: `file://<projekt>/mlruns/`
- Experimentname: `favorita_time_series_forecasting`
- Konfiguriert in `forecast_experiments.configure_mlflow`.

Eine andere Tracking-Backend-Konfiguration (z. B. Remote-Server) wird
nicht unterstuetzt und ist nicht Teil dieser Abgabe.

### Umgebungsvariablen

Es werden **keine projektspezifischen Umgebungsvariablen** verwendet.

Bei Bedarf koennen jedoch Standard-Streamlit-Variablen genutzt werden:

| Variable | Beschreibung | Default |
|----------|--------------|---------|
| `STREAMLIT_SERVER_PORT` | Port der App | `8501` |
| `STREAMLIT_SERVER_HEADLESS` | App ohne Browser-Autostart | `false` |
| `STREAMLIT_BROWSER_GATHER_USAGE_STATS` | Telemetrie | `true` |

Beispielsweise zur Aenderung des Ports:

```bash
# PowerShell
$env:STREAMLIT_SERVER_PORT = "8600"
streamlit run app/main.py

# Linux / macOS
STREAMLIT_SERVER_PORT=8600 streamlit run app/main.py
```

## Starten, Stoppen, Neustarten

### Streamlit-App starten

```bash
streamlit run app/main.py
```

Die App laeuft in derselben Konsole als Vordergrundprozess.

### Streamlit-App stoppen

`Strg + C` in der Konsole. Streamlit beendet den Server.

### Streamlit-App im Hintergrund starten (optional)

Windows PowerShell:

```powershell
Start-Process -NoNewWindow -FilePath "streamlit" -ArgumentList "run app/main.py"
```

Linux / macOS:

```bash
streamlit run app/main.py &
```

### App neustarten

Streamlit erkennt Aenderungen an der Quellcode-Datei und bietet im UI
einen `Rerun`-Button. Bei Konfigurationsaenderungen oder neuen Artefakten
ist ein voller Neustart empfehlenswert.

### Pipeline ausfuehren

Reihenfolge der Notebooks (alle aus `notebooks/`):

1. `01_data_foundation/01_setup_import.ipynb`
2. `01_data_foundation/02_scope_filtering.ipynb`
3. `01_data_foundation/03_eda.ipynb`
4. `01_data_foundation/04_data_preparation.ipynb`
5. `02_forecasting_modeling/05_feature_engineering.ipynb`
6. `02_forecasting_modeling/06_modeling_basis_split.ipynb`
7. `02_forecasting_modeling/07_baselines_classical_ts.ipynb`
8. `02_forecasting_modeling/08_ml_forecasting_model.ipynb`
9. `03_evaluation_deployment/09_evaluation_error_analysis.ipynb`
10. `03_evaluation_deployment/10_streamlit_readiness_deployment.ipynb`

### Modellexperimente per CLI

```bash
python model/run_mlflow_experiments.py
```

Erzeugt MLflow-Runs unter `mlruns/` und schreibt Vergleichsartefakte unter
`artifacts/02_forecasting_modeling/08_ml_forecasting_model/`.

## Logging

### Streamlit-Logs

Streamlit schreibt seine Logs auf `stdout` der ausfuehrenden Konsole.
Inhalte:

- HTTP-Anfragen der App
- Tracebacks bei Exceptions im UI
- Hinweise zu Browser-Verbindungen

Empfohlene Umlenkung in eine Datei:

```bash
streamlit run app/main.py > app.log 2>&1
```

### Notebook-Logs

Jedes Notebook gibt Zwischenwerte als Zellausgabe aus und schreibt
strukturierte Artefakte in `artifacts/`. Diese Artefakte (`*.json`,
`*.csv`) sind die zentrale, persistente Pruefspur.

### MLflow-Logs

Pro Run werden unter `mlruns/<experiment>/<run_id>/`:

- `meta.yaml`: Run-Status, Start-/Endzeitpunkt
- `params/`: Hyperparameter
- `metrics/`: aufgezeichnete Metriken
- `artifacts/`: hochgeladene Modell- und Validation-Artefakte

abgelegt. Inspektion entweder ueber das MLflow-UI oder direkt im
Dateisystem.

## Monitoring und Fehlererkennung

### Monitoring

- **Modellgueteindikatoren**:
  in der App ueber den Bereich `App-Metriken` sichtbar.
- **Validation-Diagnostik**:
  in `eval_summary.json`. Insbesondere `validation_diagnostics`
  (Anzahl Zeilen, mean_daily_abs_error, mean_error_bias,
  pred_actual_total_ratio).
- **Abdeckung Forecast-Fenster**:
  in `app_metrics_summary.json` ueber `app_frame_rows`.

### Fehlererkennung

- **Schema-Validierung**:
  `data.data_utils.load_app_forecast_frame` wirft `ValueError` bei
  fehlenden Pflichtspalten.
- **App-Fehler-UI**:
  - leere oder fehlende Artefakte: `Kein app-taugliches Forecast-Artefakt
    gefunden.`
  - leere Serienliste: `Das App-Artefakt enthaelt keine gueltigen Serien.`
  - leere Filterergebnisse: `Fuer die gewaehlte Serie und den Horizon
    liegen keine Daten vor.`
  - ungueltiger Datumsbereich: `Das Startdatum darf nicht nach dem
    Enddatum liegen.`
- **Offene Fachliche Punkte**:
  bei Abweichungen in `open_decisions_for_app.json` werden in der App
  Klartextmeldungen im Bereich `Offene fachliche Punkte` angezeigt.

## Haeufige Fehler und ihre Loesung (Troubleshooting)

### `ModuleNotFoundError: streamlit`

Ursache: Abhaengigkeiten nicht installiert.

Loesung:

```bash
pip install -r requirements.txt
```

### `FileNotFoundError: app_forecast_frame.parquet`

Ursache: Notebook 10 wurde nicht ausgefuehrt oder das Artefakt wurde
verschoben.

Loesung:

- `notebooks/03_evaluation_deployment/10_streamlit_readiness_deployment.ipynb`
  ausfuehren oder
- die kleine Datei aus der Abgabeversion unter
  `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/`
  bereitstellen.

### `ValueError: App artifact missing required columns`

Ursache: das App-Forecast-Frame ist nicht im erwarteten Schema.

Loesung: Datei mit pandas inspizieren und die Pflichtspalten `date`,
`store_nbr`, `item_nbr` und `y_pred` ergaenzen oder das Artefakt neu
erzeugen.

### `train.csv` ist zu gross zum Committen

Ursache: das Trainings-Rohdatenfile ist mehrere GB gross.

Loesung: `train.csv` bleibt absichtlich aus dem Git-Repository
ausgeschlossen (siehe `.gitignore`). Lokal liegt es im Verzeichnis
`data/raw/`.

### Streamlit-Port ist belegt

Ursache: anderer Prozess belegt Port 8501.

Loesung: einen anderen Port verwenden:

```bash
streamlit run app/main.py --server.port 8600
```

### Pipeline scheitert bei `import tensorflow`

Ursache: TensorFlow-Installation fehlerhaft oder unvollstaendig.

Loesung:

- Python-Version pruefen (TensorFlow benoetigt eine kompatible Version).
- TensorFlow neu installieren:

  ```bash
  pip install --upgrade tensorflow
  ```

- Falls nur die XGBoost-Pipeline interessiert: den LSTM-Eintrag aus
  `model/chapter8_model_configs.json` entfernen.

### MLflow-Run laesst sich nicht oeffnen

Ursache: MLflow-UI startet, findet aber keine Runs.

Loesung: das Backend explizit auf `mlruns/` zeigen:

```bash
mlflow ui --backend-store-uri mlruns/
```

### App zeigt veraltete Daten an

Ursache: Streamlit cached interne Berechnungen.

Loesung:

- im UI ueber `Rerun` neu laden,
- bei Bedarf den Server stoppen (`Strg + C`) und erneut starten.

### Notebook bricht mit MemoryError ab

Ursache: zu wenig Arbeitsspeicher fuer den vollen Datensatz.

Loesung:

- alle anderen speicherintensiven Programme schliessen,
- ein System mit mindestens 16 GB RAM verwenden,
- die Notebooks `03_eda` und `05_feature_engineering` ggf. in kleineren
  Chunks ausfuehren.

## Update-Prozeduren

### Update der App-Logik

1. Quellcodeaenderungen unter `app/`, `data/` oder `model/`.
2. Streamlit-App stoppen (`Strg + C`).
3. Aenderungen testen mit den Schritten T11 bis T15 aus dem
   [Testerhandbuch](testerhandbuch.md).
4. App erneut starten.

### Update der Modellkandidaten

1. `model/chapter8_model_configs.json` anpassen oder neue Modelle in
   `model/forecast_experiments.py` ergaenzen.
2. `python model/run_mlflow_experiments.py` ausfuehren.
3. Notebook 9 ausfuehren, um die Modellwahl neu zu begruenden.
4. Notebook 10 ausfuehren, um neue App-Artefakte zu erzeugen.
5. App neu starten.

### Update der Rohdaten

1. Aktualisierte CSVs in `data/raw/` ablegen (gleiche Dateinamen).
2. Notebook-Pipeline vollstaendig durchlaufen lassen, um Konsistenz zu
   gewaehrleisten.
3. App-Artefakte werden in Kapitel 10 neu erzeugt.

### Update der Abhaengigkeiten

```bash
pip install --upgrade -r requirements.txt
```

Bei Major-Updates von TensorFlow, XGBoost oder pandas sollte die Pipeline
einmal komplett durchlaufen werden, um Inkompatibilitaeten frueh zu
erkennen.

## Backup-Prozeduren

### Was sollte gesichert werden

- `artifacts/03_evaluation_deployment/`
  (finale Modell- und App-Artefakte)
- `mlruns/` (vollstaendige Experimenthistorie)
- `data/raw/` (Rohdaten, nur bei aufwendigem erneutem Download)
- Notebooks und Quellcode (typischerweise ueber Git versioniert)

### Empfohlene Strategie

- Voll-Backup vor jedem groesseren Pipeline-Rerun.
- Versionierung der finalen Artefakte ueber Git (kleine Dateien sind
  explizit in `.gitignore` zugelassen).
- Tagging im Git, sobald ein Abgabestand erreicht ist.

### Wiederherstellung

1. Repository aus Git wiederherstellen oder aus dem Backup einspielen.
2. Bei Bedarf `data/raw/` und `mlruns/` aus dem Backup zurueckspielen.
3. App ueber den im Quickstart beschriebenen Weg starten.

## Sicherheits- und Datenschutzhinweise

- Die App laeuft lokal und stellt keine personenbezogenen Daten dar.
- Die Kaggle-Daten enthalten Verkaufszahlen einer veroeffentlichten
  Wettbewerbsdaten-Quelle; sie unterliegen den Nutzungsbedingungen des
  Wettbewerbs.
- Bei Weitergabe der Pipeline an Dritte sind die Kaggle-Bedingungen
  einzuhalten.

## Verweise

- Fachlicher Hintergrund: siehe [fachkonzept.md](fachkonzept.md).
- Architektur und Komponentenbeschreibung: siehe
  [architekturhandbuch.md](architekturhandbuch.md).
- Schnittstellen und Datenformate: siehe
  [schnittstellen-dokumentation.md](schnittstellen-dokumentation.md).
- Testaktivitaeten und Pruefspuren: siehe
  [testerhandbuch.md](testerhandbuch.md).

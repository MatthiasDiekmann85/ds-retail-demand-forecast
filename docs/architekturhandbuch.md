# Architekturhandbuch

Die Pipeline schreibt ihre Ergebnisse an drei Übergabepunkten auf die Festplatte. So lassen sich Datengrundlage, Modellvergleich und die Darstellung im Browser unabhängig voneinander untersuchen.

~~~mermaid
flowchart LR
    A[Kaggle-Dateien] --> B[Datenaufbereitung]
    B --> C[Merkmale und zeitliche Splits]
    C --> D[Modelltraining]
    D --> E[MLflow-Runs und Modellartefakte]
    E --> F[Evaluation und Bereitstellung]
    F --> G[Gespeicherte Tagesprognosen und Metadaten]
    G --> H[Streamlit-App]
~~~

| Komponente | Verantwortung | Übergabe |
|---|---|---|
| [Datengrundlage](../notebooks/01_data_foundation/) | Quelldaten einlesen, den fachlichen Ausschnitt bilden, untersuchen und bereinigen | Ein tägliches Panel für die Merkmalsbildung |
| [Modellierungsnotebooks](../notebooks/02_forecasting_modeling/) und [Trainingsmodul](../model/forecast_experiments.py) | Merkmale und Splits erzeugen, Baselines berechnen, Modellkandidaten trainieren und Experimente protokollieren | Vorhersagen und Kennzahlen je Lauf, gespeicherte Modelle und lokaler MLflow-Verlauf |
| [Evaluation und Bereitstellung](../notebooks/03_evaluation_deployment/) | Läufe vergleichen, eine Modellvariante auswählen und die Darstellung einer Beispielreihe vorbereiten | Tagesprognosen und Metadaten für die App sowie ein Modell-Bundle für spätere Inferenz |
| [Streamlit-Einstieg](../app/main.py) | Daten über die [Lade- und Filterfunktionen](../data/data_utils.py) einlesen, den gewählten Zeitraum anzeigen und exportieren | Diagramm, Tabelle und CSV werden aus derselben gefilterten Datenmenge aufgebaut |

Beim Öffnen der App liegen die Prognosen bereits vor. Änderungen am Datumsfilter wirken unmittelbar auf die Anzeige. Eine Änderung am trainierten Modell wird erst sichtbar, wenn die Bereitstellung neue Tagesprognosen geschrieben hat. Die [App-Konfiguration](../app/config.py) legt die Pfade zu diesen Artefakten fest. Die Dateiformate und ihre Pflichtfelder stehen in der [Schnittstellendokumentation](schnittstellen-dokumentation.md).

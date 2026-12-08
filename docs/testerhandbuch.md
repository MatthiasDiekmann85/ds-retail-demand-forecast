# Testerhandbuch

## Mit den mitgelieferten Ergebnissen prüfen

Die folgenden Referenzwerte gelten für den gespeicherten Projektstand. Für die Bedienprüfungen die Demo wie im [Betriebshandbuch](betriebshandbuch.md#demo-lokal-starten) starten. Kennzahlen mit Rundung auf die angezeigten Dezimalstellen vergleichen.

| Prüfung | Vorgehen | Erwartung |
|---|---|---|
| Zeitliche Abdeckung | Im Forecast-Frame pro Serie Datum, Anzahl eindeutiger Tage und doppelte Schlüssel prüfen. | Für Filiale 24 und Artikel 115894 genau 90 unterschiedliche Kalendertage vom 01.01. bis 31.03.2014, je Tag eine Zeile. |
| Zeitraumfilter | 7-Tage-Modus wählen, dann Start- und Enddatum auf denselben Tag setzen. | Zunächst sieben Tageszeilen, danach genau eine. Diagramm, Tabelle und CSV beziehen sich auf dieselbe Auswahl. |
| Serienkennzahlen | 90-Tage-Modus und das vollständige Datumsfenster wählen. Aus der Tabelle die Differenz Prognose minus Ist bilden. | Mittelwert der absoluten Differenzen 5,5318 Einheiten, RMSE 7,4603, mittlere Differenz 0,0033, Verhältnis der Summen 1,0002. |
| CSV | Einen Zeitraum eingrenzen und die CSV mit der Tabelle vergleichen. | Datum, Kennungen, Tageswerte und Zeilenzahl stimmen überein. Die Spaltenfolge entspricht dem [Exportformat](schnittstellen-dokumentation.md#python-und-export). |
| Ungültige Auswahl | Ein Enddatum vor dem Startdatum wählen. | Die App zeigt einen Hinweis und bricht die Darstellung dieses Zeitraums ab. |
| Loader und Statushinweise | Den Loader mit einem fehlenden Pfad bzw. einer separaten Testdatei ohne `y_pred` aufrufen. Die Statuswerte der gespeicherten JSON-Datei mit den Erwartungen in `app/main.py` vergleichen. | Fehlender Pfad ergibt einen leeren Frame, fehlende Pflichtspalte einen `ValueError`. Im gespeicherten Zustand sind alle fünf erwarteten Statuswerte wahr. |

## Nach einem eigenen Pipeline-Lauf prüfen

| Gegenstand | Kriterium und Nachweis |
|---|---|
| Auswahl und Bereinigung | Den gefilterten Ausschnitt gegen das [Fachkonzept](fachkonzept.md) prüfen. Im Referenzlauf weist `clean_summary.json` 4.053.133 Zeilen, 36 Spalten und 11.497 Filial-Artikel-Reihen aus. |
| Merkmale und Zeitgrenzen | Der Referenz-Featureframe enthält 62 Spalten. Einen Lag und ein gleitendes Fenster für eine einzelne Reihe aus früheren Tagen nachrechnen. Die Datumsbereiche von Training, Validierung und Test dürfen sich nicht überschneiden. |
| Vergleichsmodelle | In `baseline_metrics.csv` für `naive_lag1` auf der Validierung einen MAE von rund 2,975 prüfen. Modellvergleich und Evaluationszusammenfassung müssen denselben Kandidaten mit dem niedrigsten Validierungs-MAE ausweisen. |
| Herkunft des Modell-Bundles | Die Run-ID der Evaluationsdatei im zugehörigen MLflow-Store nachschlagen. Ein wiederholter Lauf hat eine eigene ID. Modellkennung, Parameter und Auswahlmetrik müssen zum referenzierten Lauf passen. |
| Bereitstellung | Gegen die neu erzeugte Ergebnistabelle die Zeit-, Filter- und Kennzahlenprüfungen aus dem ersten Abschnitt wiederholen. Bei Abweichungen prüfen, ob sie bereits in der Ergebnistabelle oder erst bei der Anzeige auftreten. |

Die versionierten [Evaluationswerte](../artifacts/03_evaluation_deployment/09_evaluation_error_analysis/eval_summary.json) und [App-Kennzahlen](../artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/app_metrics_summary.json) ermöglichen den Vergleich auch ohne lokalen MLflow-Store. Die Bedienprüfungen sind manuelle Prüffälle.

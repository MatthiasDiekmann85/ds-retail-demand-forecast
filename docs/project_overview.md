# Projektuebersicht

## Ziel

Das Projekt erstellt eine lokal lauffaehige Forecast-Pipeline fuer
Retail-Demand-Planning in Guayas auf Basis des Datensatzes
`Corporacion Favorita Grocery Sales Forecasting`.

Die zentrale fachliche Frage lautet:

> Wie viele Einheiten eines Artikels werden an einem gegebenen Tag im Zeitraum
> Januar bis Maerz 2014 in einer bestimmten Filiale in Guayas verkauft?

## Datenbasis

Verwendet werden lokale CSV-Rohdaten unter `data/raw/`.

Fuer den Projektscope werden nur Beobachtungen verwendet, die diese Bedingungen
erfuellen:

- Filiale in `Guayas`
- Produktfamilie in `GROCERY I`, `BEVERAGES`, `CLEANING`
- Datum vor `2014-04-01`

Damit umfasst der Scope sowohl den historischen Kontext als auch den
Forecast- und Deployment-Horizont bis `2014-03-31`.

## Forecast-Setup

- Zielvariable:
  taegliche `unit_sales`
- Granularitaet:
  `(store_nbr, item_nbr, date)`
- finaler Forecast-Zeitraum fuer die App:
  `2014-01-01` bis `2014-03-31`
- finale App-Serie:
  `Store 24 / SKU 115894`

Die finale App ist bewusst auf genau eine fachlich gepruefte Guayas-Serie
zugeschnitten. Kapitel 10 waehlt diese Serie systematisch aus allen
geeigneten Kandidaten aus.

## Repo-Rollen

- `README.md`:
  kurze Einstiegsseite und Abgabestatus
- `docs/project_overview.md`:
  fachlicher Projektkontext und Scope
- `notebooks/`:
  Analyse, Modellierung, Evaluation, Deployment
- `artifacts/`:
  erzeugte Modell-, Evaluations- und App-Artefakte
- `mlruns/`:
  offizieller lokaler MLflow-Store

## Modell- und Abgabelogik

Die finale Modellentscheidung wird in Kapitel 9 anhand der Kapitel-8-Runs
getroffen.

Finales Abgabemodell:

- `xgb_tuned`

Fachliche Begruendung:

- bestes `validation_mae` unter den Kapitel-8-Kandidaten
- bestes `validation_smape` unter den Kapitel-8-Kandidaten
- `xgb_baseline` ist nur beim `validation_rmse` minimal besser
- `lstm_baseline` ist fuer die Abgabe kein konkurrenzfaehiger Endkandidat

## App-Deployment-Logik

Kapitel 10 uebernimmt das in Kapitel 9 ausgewaehlte Modell und erstellt daraus
die finalen Streamlit-Artefakte.

Die finale Serienauswahl erfolgt ueber diese Regeln:

- nur Serien mit Vollabdeckung `2014-01-01` bis `2014-03-31`
- nur Serien mit mindestens `1000` Einheiten Gesamtumsatz im Zeitraum
- Auswahl ueber minimale Kombination aus Kalibrierungsabweichung
  (`Pred/Actual Ratio`) und `MAE`

Die finale App-Serie ist deshalb:

- `Store 24 / SKU 115894`

## Fachliche Einordnung

- Die Modellwahl ist validation-basiert begruendet.
- Der Testsplit wird nicht fuer die Modellwahl genutzt und bleibt als separater
  Holdout fuer eine finale, unverzerrte Bewertung reserviert.
- Die App ist bewusst eine kleine Demand-Planning-Demo fuer genau eine
  finale Guayas-Serie.

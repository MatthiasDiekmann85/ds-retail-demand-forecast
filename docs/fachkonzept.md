# Fachkonzept

## Fachlicher Hintergrund

Das Projekt simuliert eine konkrete Aufgabe aus der Bedarfs- und
Bestandsplanung des Lebensmitteleinzelhandels. Die Datenbasis stammt aus dem
Kaggle-Wettbewerb *Corporacion Favorita Grocery Sales Forecasting*. Dort
veroeffentlicht eine ecuadorianische Supermarktkette taegliche
Verkaufszahlen je Filiale und Artikel ueber mehrere Jahre, ergaenzt um
Stammdaten zu Filialen, Artikeln, Feiertagen, Oelpreisen und
Transaktionszahlen.

Aus dieser fachlich grossen Datenbasis wird ein konsistenter, klar
abgegrenzter Use Case herausgeloest: die Prognose des Tagesabsatzes einer
bestimmten Artikel-Filial-Kombination im ersten Quartal 2014 fuer einen
ausgewaehlten Bundesstaat. Damit ist das Projekt eine fokussierte
Demand-Planning-Demo und nicht ein allgemeines Forecast-Werkzeug.

## Ziel des Tools

Die finale Streamlit-Anwendung beantwortet eine einzelne, klar formulierte
fachliche Frage:

> Wie viele Einheiten eines ausgewaehlten Artikels werden pro Tag im Zeitraum
> 1. Januar bis 31. Maerz 2014 in einer Guayas-Filiale erwartet?

Daraus leiten sich die fachlichen Kernziele ab:

- nachvollziehbarer Bedarf je Tag fuer eine final ausgewaehlte Serie
- vergleichbarer Forecast mit echten Verkaufszahlen (Actual vs. Forecast)
- transparente Gueteinschaetzung ueber Kennzahlen wie MAE, RMSE, Bias und
  Pred/Actual Ratio
- exportierbare Tagesprognose als CSV fuer Folgesysteme

## Zielgruppe / Nutzer

Die App richtet sich an folgende fachliche Rollen:

- **Demand Planner**:
  schauen sich Tagesprognosen einer Serie an, vergleichen sie mit Ist-Werten
  und nutzen die Prognose als Diskussionsgrundlage fuer Bestellungen,
  Bestand und Personalbedarf.
- **Category Manager / Sales Analyst**:
  bewerten Saisonalitaeten, Feiertagseffekte und Werbeaktionen anhand der
  modellierten Tageswerte und der eingeblendeten Kalibrierung.
- **Projekt- und Modellverantwortliche**:
  pruefen das Modell durch die Live-Metriken auf Serienebene und die
  Validierungs-Begruendung im Hintergrund.
- **Pruefer und Begutachtende der Abgabe**:
  reproduzieren die Pipeline ueber die Notebooks, kontrollieren die
  Modellwahl und nutzen die App als praesentationsfaehigen Endpunkt.

Die App ist explizit nicht fuer technisch nicht ausgebildete Endkunden
gedacht, sondern fuer Fachanwender im Planungsumfeld.

## Fachliche Anforderungen

### Funktionale Anforderungen

- **F1 Forecast pro Tag**:
  Das System stellt fuer jeden Tag im Forecast-Fenster eine Punktprognose
  bereit.
- **F2 Forecast-Fenster Q1 2014**:
  Es deckt vollstaendig den Zeitraum 1. Januar 2014 bis 31. Maerz 2014 ab.
- **F3 Serie auswaehlen**:
  Die App stellt die final ausgewaehlte Serie zur Verfuegung und erlaubt die
  Auswahl in der Oberflaeche.
- **F4 Horizont begrenzen**:
  Der Nutzer kann das angezeigte Forecast-Fenster ueber einen N-Tages-Modus
  (`7`, `14`, `28`, `90`) eingrenzen.
- **F5 Datum eingrenzen**:
  Start- und Enddatum sind in den verfuegbaren Grenzen frei waehlbar.
- **F6 Actual vs. Forecast**:
  Es wird ein Liniendiagramm aus Ist-Verkaeufen und Prognosen angezeigt.
- **F7 Live-Metriken**:
  Die App berechnet MAE, RMSE, Mean Error Bias und Pred/Actual Ratio im
  ausgewaehlten Datumsbereich.
- **F8 Forecast-Export**:
  Die Tagesprognose mit Schluesselspalten kann als CSV heruntergeladen werden.
- **F9 Offene fachliche Punkte**:
  Wenn nicht alle dokumentierten Abgabezustaende erfuellt sind, blendet die
  App fachliche Hinweise ein.
- **F10 Pipeline-Reproduzierbarkeit**:
  Die zugrunde liegenden Modelle und Daten sind durch die Notebook-Pipeline
  reproduzierbar.

### Nicht-funktionale Anforderungen

- **N1 Lokale Lauffaehigkeit**:
  Die App laeuft vollstaendig lokal ohne externe Dienste oder Cloud-Backend.
- **N2 Reproduzierbarkeit**:
  Alle Pipeline-Schritte sind in versionierten Notebooks und einem
  MLflow-Tracking-Store dokumentiert.
- **N3 Nachvollziehbarkeit der Modellwahl**:
  Die finale Modellauswahl ist validation-basiert und ueber das Artefakt
  `eval_summary.json` dokumentiert.
- **N4 Trennung der Test-Holdout**:
  Der Testsplit darf nicht in die Modellwahl einfliessen und bleibt als
  separater Holdout reserviert.
- **N5 Datenintegritaet**:
  Die App akzeptiert nur Artefakte mit allen benoetigten Pflichtspalten
  (`date`, `store_nbr`, `item_nbr`, `y_pred`).
- **N6 Ressourcensparsam fuer Endnutzung**:
  Fuer die reine App-Nutzung sind nur kleine Artefakte erforderlich; das
  vollstaendige Daten- und MLflow-Volumen ist optional.
- **N7 Plausibilitaet der Prognose**:
  Negative Modellausgaben werden in der Inferenz auf null geklippt, damit
  keine negativen Demand-Werte ausgegeben werden.

## Fachliche Abgrenzung des Scopes

Aus den Kaggle-Rohdaten wird gezielt ein fachlich konsistenter Ausschnitt
verwendet:

- **Region**: nur Filialen im Bundesstaat `Guayas`
- **Produktfamilien**: `GROCERY I`, `BEVERAGES`, `CLEANING`
- **Zeitraum**: Datum vor dem `2014-04-01`
- **Granularitaet**: pro Tag, pro Filiale (`store_nbr`), pro Artikel (`item_nbr`)
- **Zielvariable**: tagesgenaue `unit_sales`

Nach der vollstaendigen Datenaufbereitung umfasst der Arbeitsdatensatz
`4.053.133` Zeilen ueber `36` Spalten und `11.497` Store-SKU-Serien im
Zeitraum vom `2013-01-02` bis `2014-03-31`. Die finale App ist auf genau
eine fachlich gepruefte Serie (`Store 24 / SKU 115894`) zugeschnitten.

## Fachliche Auswahlregeln der finalen Serie

Im Deployment-Schritt werden Kandidatenserien systematisch gefiltert.
Akzeptiert wird eine Serie nur, wenn sie:

- den gesamten Zeitraum 2014-01-01 bis 2014-03-31 ohne Luecken abdeckt
- im Zielzeitraum mindestens `1.000` Einheiten Gesamtumsatz erreicht
- in der Kombination aus minimaler Kalibrierungsabweichung
  (`Pred/Actual Ratio`) und minimalem `MAE` an der Spitze liegt

Diese Regeln stellen sicher, dass die App eine fachlich sinnvolle und
robuste Serie zeigt und keinen Sonderfall mit zu wenig Datenpunkten oder
extremen Verzerrungen.

## Use Cases

Im Folgenden sind die wichtigsten fachlichen Ablaeufe beschrieben.

### UC1 Tagesprognose betrachten

```mermaid
flowchart TD
    A[Planner oeffnet App] --> B[Default-Serie und 90-Tage-Modus geladen]
    B --> C[Forecast-Plot wird angezeigt]
    C --> D[Planner pruefen Verlauf]
    D --> E[Planner schliessen App oder waehlen anderen Zeitraum]
```

Auslöser: Planner moechte den prognostizierten Verlauf fuer eine bestimmte
Serie pruefen.

Ablauf:

1. Planner startet die App.
2. Die App laedt das Forecast-Artefakt und zeigt die Default-Serie an.
3. Planner sieht den Plot mit Ist- und Prognosewerten ueber das gesamte
   Forecast-Fenster.

### UC2 Datumsbereich eingrenzen

Auslöser: Planner moechte eine bestimmte Woche fuer Aktionsplanung
betrachten.

Ablauf:

1. Planner waehlt im Bedienfeld `Startdatum` und `Enddatum`.
2. Die App filtert das Forecast-Artefakt anhand dieser Grenzen.
3. Plot, Tabelle und Live-Metriken aktualisieren sich automatisch.

Fehlerfall:

- Liegt das Startdatum nach dem Enddatum, weist die App auf den Konflikt
  hin und stellt keine Daten dar.

### UC3 Horizont auf N Tage begrenzen

Auslöser: Planner moechte den kurzfristigen Forecast separat betrachten.

Ablauf:

1. Planner waehlt `N-Tages-Modus` aus den Werten `7`, `14`, `28` oder `90`.
2. Die App filtert das Forecast-Artefakt entweder ueber die Spalte
   `forecast_horizon_days` oder ueber das Datum relativ zum Forecast-Start.
3. Plot und Tabelle zeigen nur die ersten N Tage des Fensters.

### UC4 Forecast exportieren

Auslöser: Planner moechte die Prognose im Tagesschema in einem anderen
System weiterverwenden.

Ablauf:

1. Planner klickt im Bereich `Forecast-Tabelle` auf `CSV herunterladen`.
2. Die App erzeugt eine CSV mit Datum, Store, SKU und Prognose.
3. Datei wird im Browser-Download-Ordner abgelegt.

### UC5 Modellguete einordnen

Auslöser: Modellverantwortlicher moechte die Modellguete pruefen, ohne in
die Notebooks wechseln zu muessen.

Ablauf:

1. Modellverantwortlicher startet die App und waehlt den interessierenden
   Datumsbereich.
2. Die App zeigt im Metrikblock MAE, RMSE, Bias und Pred/Actual Ratio.
3. Bei aktiver Bias-Korrektur wird der validation-basierte
   Kalibrierungsfaktor als Hinweis eingeblendet.

### UC6 Pipeline reproduzieren

Auslöser: Pruefer der Abgabe moechte die Pipeline und Modellwahl
nachvollziehen.

Ablauf:

1. Pruefer kopiert das Repository.
2. Rohdaten werden unter `data/raw/` abgelegt.
3. Die zehn Notebooks werden in fest definierter Reihenfolge ausgefuehrt.
4. Am Ende liegt ein vollstaendiger MLflow-Tracking-Store unter `mlruns/`
   sowie ein neues App-Artefakt unter
   `artifacts/03_evaluation_deployment/10_streamlit_readiness_deployment/`.
5. Pruefer startet die App wie im Quickstart beschrieben.

## Fachliche Annahmen

- Die Kaggle-Rohdaten gelten als historisch korrekt und vollstaendig fuer
  den betrachteten Zeitraum.
- Negative `unit_sales`-Werte werden als Datenartefakte oder Returns
  interpretiert und im Modelltraining bzw. der Inferenz nicht-negativ
  behandelt.
- Fehlende Tagesdatensaetze einer Serie werden als Nullverkaufstage
  modelliert; rund 32,2 % des bereinigten Datensatzes sind Nullverkaufstage.
- Peak-Tage (rund 0,18 %) bleiben als Signal erhalten und werden nicht
  pauschal entfernt.
- Die Erkenntnisse aus dem Q1-2014-Fenster werden nicht automatisch in
  spaetere Zeitraeume verallgemeinert, da Markt- und Konsumstrukturen
  driften koennen.

## Fachliche Verweise

- Detaillierte Data-Cleaning-Entscheidungen: siehe
  [PROJECT_DECISIONS_DATA_CLEANING.md](PROJECT_DECISIONS_DATA_CLEANING.md).
- Technisches Konzept und Algorithmen: siehe
  [technisches-konzept.md](technisches-konzept.md).
- Architektur und Komponenten: siehe
  [architekturhandbuch.md](architekturhandbuch.md).

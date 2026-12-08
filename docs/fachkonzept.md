# Fachkonzept

## Planungsfrage und Geltungsbereich

Ein Jahres- oder Quartalsumsatz sagt wenig darüber aus, an welchem Tag Ware im Regal fehlen könnte. Für die Bedarfsplanung ist deshalb die einzelne Beobachtung ein Artikel in einer Filiale an einem Kalendertag. Die Zielgröße ist der Absatz in Einheiten.

Die Analyse betrachtet Filialen in Guayas und die Produktfamilien `GROCERY I`, `BEVERAGES` und `CLEANING` bis einschließlich März 2014. Die Demo zeigt einen historischen Ausschnitt. Die Auswahl der Beispielreihe berücksichtigt bereits beobachtete Verkäufe. Aus ihrer Güte lässt sich keine Zusage für künftige Bestellungen ableiten.

## Nutzer und Entscheidungen

| Rolle | Anwendungsfall | Benötigte Information |
|---|---|---|
| Bedarfsplanung | Eine Woche mit auffälligen Abweichungen für die nächste Planungsrunde untersuchen | Tagesgenaue Prognose und Ist-Absatz im selben Zeitraum |
| Sortimentsanalyse | Einordnen, ob sich Fehlmengen und Überschätzungen über mehrere Tage ausgleichen | Mittlerer absoluter Fehler für die Größe der Abweichung, vorzeichenbehafteter Fehler und Mengenverhältnis für deren Richtung |
| Modellverantwortliche | Prüfen, ob die Vorhersage gegenüber einer einfachen Vergleichsregel einen Vorteil bietet | Getrennter Vergleich der Verfahren auf denselben Validierungstagen und Nachweis der Auswahlentscheidung |

## Anforderungen

Prognose, Ist-Absatz, Kennzahlen und Export müssen sich auf dieselbe Zeit- und Artikelauswahl beziehen. Für die Weiterverarbeitung muss jede exportierte Zeile Datum, Filiale und Artikel erkennen lassen. Die Planung braucht eine Absatzprognose in verkauften Einheiten. Eine Bestellmenge würde zusätzlich Bestand, Lieferzeit und Sicherheitsbestand voraussetzen.

Die [Projektergebnisse](../README.md) zeigen, wie groß die Abweichungen der Beispielreihe tatsächlich ausfallen.

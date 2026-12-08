# Entscheidungen zur Datenbereinigung

Die Aufbereitung erzeugt je Filiale und Artikel eine tägliche Reihe. Dabei haben ein fehlender Tag, eine Retoure und eine ungewöhnlich hohe Verkaufsmenge unterschiedliche Bedeutungen. Die folgenden Entscheidungen sind im [Aufbereitungsnotebook](../notebooks/01_data_foundation/04_data_preparation.ipynb) nachvollziehbar.

| Befund | Behandlung | Begründung und Auswirkung |
|---|---|---|
| Negativer Absatz | `unit_sales` für die Bedarfsreihe auf mindestens null begrenzen | Retouren können den Nettoabsatz unter null drücken. Für die Modellierung wird der Tagesbedarf als nichtnegative Menge interpretiert. |
| Lücke zwischen dem ersten und letzten beobachteten Tag einer Reihe | Tagesraster für diesen Zeitraum vervollständigen, Absatz mit null auffüllen und ergänzte Tage über `is_filled_day` kennzeichnen | Ein Lag von sieben Tagen soll dieselbe zeitliche Distanz für jede Reihe haben. Null ist bei ergänzten Tagen eine Annahme. Der Datensatz unterscheidet diese Tage von beobachteten Zeilen. |
| Außergewöhnlich hoher Absatz | Spitzen über fünf Standardabweichungen anhand positiver Verkäufe je Reihe kennzeichnen (`is_peak_z5`) und die Absatzmenge beibehalten | Eine Spitze kann reale Nachfrage sein. Die Markierung macht sie für die Untersuchung auffindbar. |
| Mehrere Feiertags- oder Ereigniseinträge zum selben Datum | Kalendereinträge vor dem Zusammenführen je Tag verdichten, Ereignistyp, Eintragszahl und Verlegungen separat abbilden | Ein Verkaufstag soll beim Verknüpfen der Tabellen nur einmal in die Reihe eingehen. |
| Lücken in der Ölpreisreihe | Einen Tageskalender bilden, interpolieren und die ursprüngliche Lücke mit `oil_missing_raw` markieren | Dadurch bleibt erkennbar, welche Tagespreise aus Beobachtungen und welche aus der Ergänzung stammen. |

Im gespeicherten Aufbereitungsstand beträgt der Anteil der Nullabsätze rund 32,22 %, der Anteil markierter Spitzen rund 0,18 %. Der Nullanteil umfasst sowohl beobachtete als auch beim Auffüllen entstandene Nullen.

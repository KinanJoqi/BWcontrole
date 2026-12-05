# Fahrplanlabor · Datenmodell und Routenberechnung

Das Beispielnetz ist ein eigens erstellter Testfahrplan für einen Betriebstag. Die Werkzeuge arbeiten lokal. Haltestellennamen, Fahrten und Zeiten dienen zur Entwicklung. Sie sind keine Verbindungsauskunft für eine reale Stadt.

| Datei | Schlüssel | Bedeutung |
| --- | --- | --- |
| stations.csv | id | Name, Breite, Länge, Mindestumsteigezeit in Minuten |
| calls.csv | trip + seq | Linienname, Station, Ankunft und Abfahrt eines Halts |
| walks.csv | origin → destination | gerichtete Fußverbindung mit Dauer in Minuten |

Eine Fahrt darf Stationen wiederholt besuchen. Mehrere Fahrten können denselben Liniennamen haben. Die Sequenznummer legt die Reihenfolge fest. Zeiten nach Mitternacht können als 24:10 bis 47:59 angegeben werden. Ein Betriebstag wiederholt sich nicht automatisch. Die Abfahrt an jeder Station muss mindestens so spät wie die Ankunft sein.

## Drei Zustände je Reise

Die Suche unterscheidet Ankunft an einer Station, Bereitschaft zum Einstieg und einen konkreten Halt einer konkreten Fahrzeugfahrt. Im Fahrzeug weiterzufahren spart die Mindestumsteigezeit. Wer aussteigt, kann sofort einen Fußweg beginnen. Vor dem nächsten Einstieg gilt die Umsteigezeit der Einstiegsstation. Beim Reisebeginn ist der Fahrgast bereits einstiegsbereit.

Eine Prioritätswarteschlange verarbeitet den frühesten bekannten Zeitpunkt zuerst. Der Abfahrtsindex ist je Station sortiert. Eine binäre Suche überspringt verpasste Fahrten. Bei gleich früher Ankunft liefert das Werkzeug eine mögliche Reise. Das Ergebnis optimiert die Ankunftszeit. Preise, Zahl der Umstiege und Gehkomfort sind keine Optimierungsziele.

## Drei Versuche

1. Suche von HA nach UN um 08:00 und dann um 08:01. Vergleiche Linie und Ankunft.
2. Suche die von HA in 20 Minuten erreichbaren Haltestellen. Senke das Budget auf 10 Minuten und vergleiche die Liste.
3. Suche von WE nach UN um 23:57. Die Ankunft liegt nach Mitternacht. Unterwegs bleiben die Angaben dem ursprünglichen Betriebstag zugeordnet.

GeoJSON enthält pro Fahrt oder Fußweg einen Linienzug durch die beteiligten Stationen. Diese Darstellung verbindet Haltepunkte direkt. Sie enthält keine vermessene Gleis- oder Gehweggeometrie.

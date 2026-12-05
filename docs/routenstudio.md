# Routenstudio und Betriebsvarianten

Starte das Fahrplanlabor und öffne den Menüpunkt „Zum Routenstudio“. Eine fiktive Beispieldatei ist bereits geladen. Du kannst den gesamten CSV-Text bearbeiten oder eine UTF-8-Datei vom Gerät laden. „Prüfen“ verwendet dieselben Feld- und Koordinatenregeln wie das ursprüngliche Kommandozeilenwerkzeug. Änderungen werden erst beim Download als Datei gespeichert. Die Prüfung schreibt keine Daten in die öffentliche Karte.

Die Auswertung zählt Halte, summiert die sphärischen Abstände aufeinanderfolgender Haltepunkte und zeigt das längste Teilstück. Die Luftliniendistanz ist keine Aussage zur tatsächlichen Streckenlänge. Kandidaten für Übergänge benötigen einen nach Unicode-Normalisierung gleich geschriebenen Namen und höchstens 250 Meter Abstand. Sie werden über räumliche Zellen gesucht. Wiederholungen eines Halts im selben Routenpaar werden auf das nächstgelegene Paar reduziert. Gleiche Liniennamen und IDs dürfen mehrfach auftreten.

![Routenstudio mit Beispieldaten und Übergangskandidaten](routenstudio.png)

## Betriebsvariante im Terminal

```bash
python3 -m fahrplan examples/fahrplan impact examples/fahrplan/stadtfest.json HA 08:00 --minutes 30
```

Die JSON-Datei streicht einzelne Fahrten und verschiebt alle Halte ausgewählter anderer Fahrten um dieselbe Zahl von Minuten. Die Auswertung vergleicht die früheste Ankunft für jede Station mit dem ursprünglichen Netz. Beim Campus verschiebt sich die früheste Ankunft von 08:15 auf 08:25. „lost“ bedeutet, dass die Station innerhalb des angegebenen Budgets keine Verbindung mehr hat. Ein später fahrender Bus kann umgekehrt einen zuvor verpassten Anschluss ermöglichen.

## Lokale HTTP-Schnittstelle

| Pfad | Eingabe | Ausgabe |
| --- | --- | --- |
| GET /api/stations | keine | Stationsnamen und Koordinaten |
| GET /api/network | keine | Linienabschnitte und gerichtete Fußwege |
| GET /api/journey | origin, destination, time | früheste Reise oder null |
| GET /api/reachable | origin, time, budget | erreichbare Stationen |
| POST /api/route-audit | UTF-8-CSV im Body bis 2 MB | Linienstatistik, Übergangskandidaten und GeoJSON |

Alle Schreibaktionen im Editor sind Downloads auf dem eigenen Gerät. Der Server lauscht auf der Loopback-Adresse.

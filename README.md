# BWcontrole

**Interaktive Karte für gemeldete Fahrkartenkontrollen im deutschen Nahverkehr.**

[**BWcontrole öffnen →**](https://bwcontrole.app/)

BWcontrole verbindet eine Deutschlandkarte für Bahnmeldungen mit eigenen Stadtansichten für den Nahverkehr vor Ort. So kann man entweder überregional nach einer Bahnlinie schauen oder sich auf das Netz einer einzelnen Stadt konzentrieren.

## Fahrplanlabor und Routenstudio

Die lokalen Werkzeuge ergänzen die öffentliche Karte um eine eigene Entwicklungsumgebung. Das **Fahrplanlabor** sucht Reisen und zeigt erreichbare Stationen. Das **Routenstudio** liest und bearbeitet CSV-Daten, berechnet Haltestellenabstände, findet mögliche Übergänge zwischen gleichnamigen Haltestellen und exportiert GeoJSON. Beide Oberflächen laufen ohne externe Kartendienste.

![Reise von Hauptbahnhof zum Campus im lokalen Fahrplanlabor](docs/preview.png)

```bash
python3 -m fahrplan.web examples/fahrplan
```

Öffne anschließend `http://127.0.0.1:8765`. Der Link „Zum Routenstudio“ öffnet den Editor. Das fiktive Netz umfasst **12 Stationen, 26 Fahrten, 120 Halte und 8 gerichtete Fußwege**. Es dient zum reproduzierbaren Testen. Die öffentliche App verwendet ihre eigenen Verkehrs- und Meldedaten.

| Experiment | Befehl |
| --- | --- |
| Reise mit Umstiegen und Fußwegen | `python3 -m fahrplan examples/fahrplan journey HA UN 08:00` |
| Erreichbarkeit innerhalb von 20 Minuten | `python3 -m fahrplan examples/fahrplan reachable HA 08:00 --minutes 20` |
| Fahrtausfälle und Verspätungen auswerten | `python3 -m fahrplan examples/fahrplan impact examples/fahrplan/stadtfest.json HA 08:00 --minutes 30` |
| Routendateien vor einem Import prüfen | `python3 routes.py check examples/routes.csv` |

[Fahrplandaten und Suchverfahren](docs/fahrplan.md) · [Routenstudio und Szenarien](docs/routenstudio.md)

## Was die App kann

| Bereich | Funktionen |
| --- | --- |
| **Deutschlandkarte** | Bahnmeldungen für einen auswählbaren Zeitraum ansehen. Beim Herauszoomen fasst die Karte Punkte zusammen; beim Antippen werden Details wie Station, Linie, Richtung und Alter der Meldung sichtbar. |
| **Stadtansichten** | Nahverkehrsnetze in 95 Städten erkunden, darunter Pforzheim, Berlin, Hamburg, Köln und München. Je nach Stadt lassen sich etwa Bus, Tram, U-Bahn oder S-Bahn einblenden und einzelne Linien auswählen. |
| **Meldungen** | Über „Kontrolle melden“ eine eigene Beobachtung einreichen. Bei gleichnamigen Bahnlinien hilft die Auswahl des Bundeslands bei der Zuordnung. |
| **Suche & Statistik** | Die Liste „Aktuelle Bahnmeldungen“ nach Linie, Bahnhof oder Richtung durchsuchen. „Aktivste Linien“ zeigt, für welche Linien auf der Deutschlandkarte in den letzten 24 Stunden besonders viele Meldungen vorlagen. |

## Technik

- **Frontend:** HTML, CSS und JavaScript. Die Oberfläche funktioniert am Computer und auf dem Handy, ohne separate App-Installation.
- **Karte:** MapLibre GL JS stellt Linien, Haltestellen und Meldungspunkte dar. Auf der Deutschlandkarte werden nahe Punkte bei niedriger Zoomstufe gebündelt.
- **Backend:** Supabase mit PostgreSQL für Routen und Meldungen. Supabase Realtime aktualisiert die Karte bei neuen Einträgen.
- **Hosting:** Cloudflare Pages liefert die Web-App aus.

## Daten und Grenzen

Die Abdeckung und Genauigkeit der Linienverläufe unterscheiden sich je nach Stadt und verfügbarer Quelle. Quellen und Lizenzen stehen in der jeweiligen Kartenansicht. Temporäre Umleitungen und kurzfristige Fahrplanänderungen können von der Karte abweichen.

Die Karte enthält neben Nutzermeldungen auch **automatisch erzeugte Beispielmeldungen**. Ein Punkt ist deshalb kein Beleg dafür, dass an diesem Ort gerade tatsächlich kontrolliert wird. Die App ist keine offizielle Auskunft eines Verkehrsunternehmens.

## Routen vor dem Import prüfen

Das beiliegende Python-Werkzeug prüft die fünf Spalten `id,name,bundesland,color,stops` des Routen-Editors. Es meldet fehlerhafte Zeilen und die betroffene Haltestelle. Gültige Routen lassen sich als GeoJSON in einem Kartenprogramm ansehen. Python 3.10+ genügt.

```bash
python3 routes.py check examples/routes.csv
python3 routes.py geojson examples/routes.csv > routes.geojson
python3 -m unittest discover -s tests
```

Die Beispieldatei enthält zwei gekürzte S5-Datensätze. Jede CSV-Zeile ergibt ein eigenes GeoJSON-Feature. ID und Name dürfen sich wiederholen, auch bei Varianten im selben Bundesland. Die Haltestellen stehen im CSV als `Name|Breite|Länge`, im GeoJSON verwendet jede Koordinate die Reihenfolge `[Länge, Breite]`. Eine Linie braucht mindestens zwei Haltestellen. Die direkte Verbindung der Punkte visualisiert ihre Reihenfolge und bildet keinen vermessenen Gleisverlauf ab.

Die Prüfung läuft lokal. Der vollständige Kartenbetrieb mit Supabase ist auf [bwcontrole.app](https://bwcontrole.app/) erreichbar.

# BWcontrole

**Interaktive Karte für gemeldete Fahrkartenkontrollen im deutschen Nahverkehr.**

[**BWcontrole öffnen →**](https://bwcontrole.app/)

BWcontrole verbindet eine Deutschlandkarte für Bahnmeldungen mit eigenen Stadtansichten für den Nahverkehr vor Ort. So kann man entweder überregional nach einer Bahnlinie schauen oder sich auf das Netz einer einzelnen Stadt konzentrieren.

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

## Dieses Repository

Hier ist das Projekt dokumentiert. Die nutzbare Version läuft auf [bwcontrole.app](https://bwcontrole.app/); dieses Repository enthält keinen Quellcode für einen eigenen Betrieb.

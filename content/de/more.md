---
title: "Mehr für Nerds"
short: Mehr
checked: 2026-12-06
---

<p class="lead">Zusätzliches für alle, die tiefer einsteigen wollen. Für das Wichtigste auf der [Startseite](index.html) brauchst du nichts davon.</p>

## Kommunizieren ohne Internet {#funk}

Wenn Mobilfunk und Internet ausfallen, funktionieren diese Wege zwischen Menschen in der Nähe weiter. Richte sie jetzt ein und teste sie mit den Leuten, die du erreichen willst.

- **[MeshCore](https://en.wikipedia.org/wiki/MeshCore)** schickt kurze Textnachrichten über Funk, keine Sprache: Es ist kein Walkie-Talkie. [Meshtastic](https://en.wikipedia.org/wiki/Meshtastic) ist ein ähnliches, aber eigenes System, und die beiden können nicht miteinander. Das Berliner MeshCore-Netz ist viel größer, mit mehreren hundert Repeatern, deshalb ist hier MeshCore die richtige Wahl. Du brauchst ein kleines Funkgerät, zum Beispiel einen Seeed Wio Tracker L1 Pro, gekoppelt mit der kostenlosen MeshCore-App auf dem Handy. Es kostet etwa 45 € bei AliExpress (Lieferzeit etwa zwei Wochen) oder etwa 60 € bei Amazon (ein paar Tage). Ein Gerät reicht in der Stadt etwa 0,5-2 km weit, aus einem hohen Fenster weiter. Berlin hat mehrere hundert feste Repeater, die Nachrichten durch die Stadt tragen, aber bei einem langen Stromausfall gehen die ohne Akku aus. Rechne also mit Kontakt in deiner Gegend.
  - Berliner Einstellungen: Preset "EU/UK (Narrow)" (869.618 MHz, 62.5 kHz, SF8, CR8). Stell die Region auf `de-bebb`, sonst ignorieren manche Repeater deine Nachrichten.
  - Test: Schick `test` in den Kanal `#test`. Berliner Bots antworten mit dem Weg, den deine Nachricht genommen hat.
  - Für deine eigene Gruppe nimm Direktnachrichten oder einen privaten Kanal. Hashtag-Kanäle sind öffentlich.
  - Speichere App und Firmware offline und schalte automatische Updates aus, damit dir kein Update das Gerät kaputtmacht, wenn du es brauchst.
  - Das Netz live ansehen: [Berliner Abdeckungskarte](https://ber.meshmapper.net/), [Berliner Nachrichten](https://analyzer.letsmesh.net/packets?region=BER). Fragen kannst du im [Berliner Mesh-Forum](https://forum.chaosmesh.net/) stellen; Treffen gibt es in der c-base.
- **Bitchat** (kostenlose App, iPhone und Android) schickt Nachrichten per Bluetooth von Handy zu Handy. Jedes Handy mit der App gibt Nachrichten weiter. So reicht es über ein Haus oder ein paar Straßen, weiter, wo viele die App haben. Installier sie, bevor du sie brauchst.
- **Briar** (kostenlos, nur Android) macht dasselbe über Bluetooth und WLAN, mit guter Sicherheit.
- **PMR446-Funkgeräte** (etwa 30-50 € pro Paar, ohne Anmeldung) übertragen Sprache, über ein paar hundert Meter bis ein paar Kilometer. Die einfachste Lösung, um beim Einkaufen oder Wasserholen in Kontakt zu bleiben.

## Wikipedia offline {#wikipedia}

Installier die kostenlose [Kiwix-App](src:kiwix-apps). Lade in der App oder auf [library.kiwix.org](src:kiwix-library) "Wikipedia medicine" (etwa 1 GB, nur Text) oder die meistgelesenen Wikipedia-Artikel (etwa 2,6 GB) herunter. Beide sind auf Englisch und funktionieren ohne Internet.

## Kartendaten {#daten}

- [Straßenbrunnen für Karten-Apps](src:pumps-gpx) (GPX, {{size:berlin/notbrunnen_hand_pumps.gpx}}): für Organic Maps, OsmAnd und ähnliche Apps. © OpenStreetMap-Mitwirkende, ODbL.
- [Straßenbrunnen als Tabelle](src:pumps-csv) (CSV): Export aus OpenStreetMap, November 2026.
- [Katastrophenschutz-Leuchttürme als Tabelle](src:kat-csv) (CSV): die Liste des Berliner Senats mit Katastrophenschutz-Leuchttürmen und Infopunkten, November 2026.

## Lizenzen {#lizenzen}

- [Woher jede Datei kommt, und ihre Lizenz](src:rights) (auf Englisch)
- [Leaflet-Lizenz](src:leaflet) (die Karte wird mit Leaflet gezeichnet)

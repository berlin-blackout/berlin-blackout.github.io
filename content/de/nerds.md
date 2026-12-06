---
title: "Mehr für Nerds"
short: Mehr
checked: 2026-12-06
---

<p class="lead">Zusätzliches für alle, die tiefer einsteigen wollen. Für das Wichtigste auf der [Startseite](./) brauchst du nichts davon.</p>

## Kommunizieren ohne Internet {#funk}

Wenn Mobilfunk und Internet ausfallen, funktionieren diese Wege zwischen Menschen in der Nähe weiter. Richte sie jetzt ein und teste sie mit den Leuten, die du erreichen willst.

- **[MeshCore](https://en.wikipedia.org/wiki/MeshCore)**: Wenn du bei einem Stromausfall mit jemandem in einem anderen Teil der Stadt in Kontakt bleiben musst, zum Beispiel mit deinen älteren Eltern, lohnt sich MeshCore. Es schickt kurze Textnachrichten über Funk, keine Sprache: Es ist kein Walkie-Talkie. [Meshtastic](https://en.wikipedia.org/wiki/Meshtastic) ist ein ähnliches, aber eigenes System, und die beiden können nicht miteinander. Das Berliner MeshCore-Netz ist viel größer, mit mehreren hundert Repeatern, deshalb ist hier MeshCore die richtige Wahl. Du brauchst ein kleines Funkgerät, zum Beispiel einen Seeed Wio Tracker L1 Pro, gekoppelt mit der kostenlosen MeshCore-App auf dem Handy. Es kostet etwa 45 € bei AliExpress (Lieferzeit etwa zwei Wochen) oder etwa 60 € bei Amazon (ein paar Tage). Ein Gerät reicht in der Stadt etwa 0,5-2 km weit, aus einem hohen Fenster weiter. Berlin hat mehrere hundert feste Repeater, die Nachrichten durch die Stadt weiterleiten. Eine Nachricht kann also über mehrere Stationen ("Hops") laufen, bis sie ankommt. Manche Repeater laufen mit Solarpanel und Akku, andere am Stromnetz. Wie gut das Netz einen Stromausfall übersteht, ist deshalb unklar. Welche Repeater in deiner Nähe mit Solarstrom laufen, siehst du auf der [MeshCore-Karte](https://map.meshcore.io/): Sie haben meist ein ☀️ oder "Solar" im Namen. Im Dezember 2026 waren das etwa 70 der rund 490 Repeater rund um Berlin.
  - Berliner Einstellungen: Preset "EU/UK (Narrow)" (869.618 MHz, 62.5 kHz, SF8, CR8). Stell die Region auf `de-bebb`, sonst ignorieren manche Repeater deine Nachrichten.
  - Nachrichten bleiben in der Region. Damit das Netz nicht überlastet wird, geben Repeater nur Nachrichten aus der näheren Umgebung weiter. Selbst wenn alle Repeater laufen, kommt eine Nachricht also kaum über Berlin und Brandenburg hinaus.
  - Test: Schick `test` in den Kanal `#test`. Berliner Bots antworten mit dem Weg, den deine Nachricht genommen hat.
  - Für deine eigene Gruppe nimm Direktnachrichten oder einen privaten Kanal. Hashtag-Kanäle sind öffentlich.
  - Speichere App und Firmware offline und schalte automatische Updates aus, damit dir kein Update das Gerät kaputtmacht, wenn du es brauchst.
  - Sieh zu, wie die Nachrichten [live](https://analyzer.meshcorenetz.de/#map) hin und her fliegen.
- **Bitchat** (kostenlose App, iPhone und Android) schickt Nachrichten per Bluetooth von Handy zu Handy. Jedes Handy mit der App gibt Nachrichten weiter. So reicht es über ein Haus oder ein paar Straßen, weiter, wo viele die App haben. Installier sie, bevor du sie brauchst.
- **Briar** (kostenlos, nur Android) macht dasselbe über Bluetooth und WLAN, mit guter Sicherheit.

## Strom ohne Netz {#strom}

- **Ein Balkonkraftwerk** besteht aus zwei Solarmodulen und einem kleinen Wechselrichter, der in eine normale Steckdose kommt, neu etwa 200-350 €. Auf einem sonnigen Balkon ohne Schatten spart es grob 70-120 € im Jahr an Stromkosten und hat sich so nach ein paar Jahren bezahlt gemacht. Als Mieter hast du seit 2024 ein Recht darauf, frag aber vorher deinen Vermieter und melde die Anlage online im Marktstammdatenregister an (kostenlos).
- **Der Haken:** Bei einem Stromausfall schaltet sich der Wechselrichter ab, so will es das Gesetz. Das Balkonkraftwerk allein liefert also keinen Strom, wenn das Netz weg ist.
- **Für einen Stromausfall** steckst du ein Modul vom Wechselrichter ab und schließt es an eine Powerstation an (Jackery, EcoFlow, Anker und ähnliche). Prüf vorher den Solareingang: Balkonmodule liefern etwa 37-50 Volt, die Powerstation muss also bis etwa 60 V vertragen. Viele Geräte ab 500 Wh können das, kleine oft nur bis 28 V. Manche Balkonspeicher haben auch eine Notstromsteckdose, die ohne Netz funktioniert.
- **Der Akku:** Eine Powerstation mit 500-1.000 Wh kostet etwa 300-500 €. Nimm eine mit LiFePO4-Akku (Lithium-Eisenphosphat): Die halten Tausende Ladezyklen, grob zehn Jahre, und fangen viel seltener Feuer als andere Lithium-Akkus.
- **Das Kabel nach drinnen:** Eine flache Fensterdurchführung (etwa 10-20 €) passt durch ein geschlossenes Fenster oder die Balkontür, du musst also nichts bohren. Die Powerstation kann dann drinnen im Warmen stehen. Das ist wichtig, denn LiFePO4-Akkus laden unter null Grad nicht.
- **Winter:** Im Dezember liefert ein Modul nur etwa ein Zehntel seiner Sommerleistung. Lade die Powerstation also an der Steckdose, solange das geht.

## Wikipedia offline {#wikipedia}

Installier die kostenlose [Kiwix-App](src:kiwix-apps). Lade in der App oder auf [library.kiwix.org](src:kiwix-library) "Wikipedia medicine" (etwa 1 GB, nur Text) oder die meistgelesenen Wikipedia-Artikel (etwa 2,6 GB) herunter. Beide sind auf Englisch und funktionieren ohne Internet.

## Kartendaten {#daten}

- [Straßenbrunnen für Karten-Apps](src:pumps-gpx) (GPX, {{size:berlin/notbrunnen_hand_pumps.gpx}}): für Organic Maps, OsmAnd und ähnliche Apps. © OpenStreetMap-Mitwirkende, ODbL.
- [Straßenbrunnen als Tabelle](src:pumps-csv) (CSV): Export aus OpenStreetMap, November 2026.
- [Katastrophenschutz-Leuchttürme als Tabelle](src:kat-csv) (CSV): die Liste des Berliner Senats mit Katastrophenschutz-Leuchttürmen und Infopunkten, November 2026.

## Lizenzen {#lizenzen}

- [Woher jede Datei kommt, und ihre Lizenz](src:rights) (auf Englisch)
- [Leaflet-Lizenz](src:leaflet) (die Karte wird mit Leaflet gezeichnet)

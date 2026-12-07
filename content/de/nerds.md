---
title: "Mehr für Nerds"
short: Mehr
checked: 2026-12-07
---

<p class="lead">Hier findest du mehr, falls du tiefer einsteigen möchtest. Für die Grundlagen auf der [Startseite](./) brauchst du das alles nicht.</p>

## In Kontakt bleiben ohne Internet {#funk}

Mit diesen Apps und Geräten kannst du Menschen in der Nähe auch dann erreichen, wenn Mobilfunk und Internet ausfallen. Richte sie jetzt ein. Teste sie mit den Leuten, mit denen du in Kontakt bleiben willst.

- **[MeshCore](https://en.wikipedia.org/wiki/MeshCore)**: Du willst bei einem Stromausfall jemanden in einem anderen Teil der Stadt erreichen, etwa deine älteren Eltern? Dafür kann sich MeshCore lohnen. Es sendet nur kurze Textnachrichten über Funk. Sprechen kannst du damit nicht, es ist kein Walkie-Talkie. [Meshtastic](https://en.wikipedia.org/wiki/Meshtastic) ist ein ähnliches System. Die beiden Systeme können aber keine Nachrichten miteinander austauschen. In Berlin ist das MeshCore-Netz mit mehreren hundert Repeatern viel größer. Hier ist MeshCore deshalb die bessere Wahl. Du brauchst ein kleines Funkgerät, etwa einen Seeed Wio Tracker L1 Pro. Das verbindest du mit der kostenlosen MeshCore-App auf deinem Handy. Das Gerät kostet bei AliExpress etwa 45 € (Lieferzeit etwa zwei Wochen), bei Amazon etwa 60 € (ein paar Tage). In der Stadt reicht es etwa 0,5-2 km weit. Von einem hoch gelegenen Fenster aus kommt es weiter. Mehrere hundert fest installierte Repeater leiten die Nachrichten durch Berlin weiter. Eine Nachricht kann über mehrere dieser Stationen ("Hops") ihr Ziel erreichen. Manche Repeater laufen mit Solarpanel und Akku, andere hängen am Stromnetz. Wie gut das Netz bei einem Stromausfall funktioniert, ist deshalb unklar. Repeater mit Solarstrom findest du auf der [MeshCore-Karte](https://map.meshcore.io/). Sie haben meist ein ☀️ oder "Solar" im Namen. Im Dezember 2026 waren das etwa 70 der rund 490 Repeater rund um Berlin.
  - Einstellungen für Berlin: Preset "EU/UK (Narrow)" (869.618 MHz, 62.5 kHz, SF8, CR8). Stell die Region auf `de-bebb`, sonst ignorieren manche Repeater deine Nachrichten.
  - Nachrichten bleiben in der Region. Damit das Netz nicht überlastet wird, leiten Repeater nur Nachrichten aus der näheren Umgebung weiter. Auch wenn alle Repeater laufen, kommt eine Nachricht deshalb kaum über Berlin und Brandenburg hinaus.
  - Zum Testen: Schick `test` in den Kanal `#test`. Berliner Bots zeigen dir als Antwort, welchen Weg deine Nachricht genommen hat.
  - Nutze für deine eigene Gruppe Direktnachrichten oder einen privaten Kanal. Hashtag-Kanäle sind öffentlich.
  - Speichere App und Firmware so, dass du sie ohne Internet installieren kannst. Schalte automatische Updates aus. So kann dir kein Update das Gerät lahmlegen, wenn du es brauchst.
  - Schau dir [live](https://analyzer.meshcorenetz.de/#map) an, wie die Nachrichten durchs Netz wandern.
- **Bitchat** (kostenlose App für iPhone und Android) sendet Nachrichten per Bluetooth von Handy zu Handy. Jedes Handy, auf dem die App läuft, leitet Nachrichten weiter. So erreichst du andere im selben Haus oder ein paar Straßen weiter. Wo viele die App nutzen, reicht sie weiter. Installier sie, bevor du sie brauchst.
- **Briar** (kostenlos, nur für Android) funktioniert ähnlich über Bluetooth und WLAN und ist gut abgesichert.

## Strom ohne Netz {#strom}

- **Ein Balkonkraftwerk** besteht aus zwei Solarmodulen und einem kleinen Wechselrichter. Den steckst du in eine normale Steckdose. Neu kostet das zusammen etwa 200-350 €. Auf einem sonnigen Balkon ohne Schatten sparst du damit grob 70-120 € Stromkosten im Jahr. Nach ein paar Jahren hast du den Kaufpreis also wieder raus. Als Mieter hast du seit 2024 ein Recht darauf. Frag aber vorher deinen Vermieter und melde die Anlage online im Marktstammdatenregister an. Das ist kostenlos.
- **Der Haken:** Bei einem Stromausfall schaltet sich der Wechselrichter ab. Das ist gesetzlich vorgeschrieben. Das Balkonkraftwerk allein liefert dir dann keinen Strom.
- **Für einen Stromausfall** trennst du ein Solarmodul vom Wechselrichter und schließt es an eine Powerstation an (Jackery, EcoFlow, Anker und ähnliche). Prüf vorher deren Solareingang: Balkonmodule liefern etwa 37-50 Volt. Die Powerstation muss also eine Eingangsspannung bis etwa 60 V vertragen. Viele Geräte ab 500 Wh können das, kleine vertragen oft nur bis 28 V. Manche Balkonspeicher haben auch eine Notstromsteckdose, die ohne Stromnetz funktioniert.
- **Der Akku:** Eine Powerstation mit 500-1.000 Wh kostet etwa 300-500 €. Nimm eine mit LiFePO4-Akku (Lithium-Eisenphosphat). Diese Akkus halten Tausende Ladezyklen und ungefähr zehn Jahre. Sie fangen viel seltener Feuer als andere Lithium-Akkus.
- **Das Kabel nach drinnen:** Eine flache Fensterdurchführung (etwa 10-20 €) passt durch ein geschlossenes Fenster oder eine geschlossene Balkontür. Du musst also nichts bohren. Die Powerstation kann so drinnen im Warmen stehen. Das ist wichtig: LiFePO4-Akkus lassen sich unter null Grad nicht laden.
- **Winter:** Im Dezember liefert ein Modul nur etwa ein Zehntel so viel Strom wie im Sommer. Lade die Powerstation deshalb an der Steckdose, solange das geht.

## Wikipedia offline {#wikipedia}

Installier die kostenlose [Kiwix-App](src:kiwix-apps). Lade in der App oder auf [library.kiwix.org](src:kiwix-library) "Wikipedia medicine" (etwa 1 GB, nur Text) oder die meistgelesenen Wikipedia-Artikel (etwa 2,6 GB) herunter. Beide sind auf Englisch und funktionieren ohne Internet.

## Kartendaten {#daten}

- [Straßenbrunnen für Karten-Apps](src:pumps-gpx) (GPX, {{size:berlin/notbrunnen_hand_pumps.gpx}}): für Organic Maps, OsmAnd und ähnliche Apps. © OpenStreetMap-Mitwirkende, ODbL.
- [Straßenbrunnen als Tabelle](src:pumps-csv) (CSV): Export aus OpenStreetMap, November 2026.
- [Katastrophenschutz-Leuchttürme als Tabelle](src:kat-csv) (CSV): die Liste des Berliner Senats mit Katastrophenschutz-Leuchttürmen und Infopunkten, November 2026.

## Lizenzen {#lizenzen}

- [Herkunft und Lizenz jeder Datei](src:rights) (auf Englisch)
- [Leaflet-Lizenz](src:leaflet) (Leaflet ist die Software für die Karte)
- [Lizenzen von pdf-lib und html2canvas](src:pdf-libs) (damit macht die Karte dein Blatt als PDF; auf Englisch)

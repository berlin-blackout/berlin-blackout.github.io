---
title: "Mehr für Nerds"
short: Mehr
checked: 2026-12-07
---

<p class="lead">Hier findest du weitere Infos, falls du tiefer einsteigen möchtest. Für die Grundlagen auf der [Startseite](./) brauchst du nichts davon.</p>

## In Kontakt bleiben ohne Internet {#funk}

Mit diesen Apps und Geräten kannst du Menschen in der Nähe auch dann erreichen, wenn Mobilfunk und Internet ausfallen. Richte sie jetzt ein und teste sie mit den Leuten, die du erreichen willst.

- **[MeshCore](https://en.wikipedia.org/wiki/MeshCore)**: Wenn du bei einem Stromausfall jemanden in einem anderen Stadtteil erreichen musst, etwa ältere Eltern, kann sich MeshCore lohnen. Es überträgt kurze Textnachrichten per Funk, aber keine Sprache, es ist also kein Walkie-Talkie. [Meshtastic](https://en.wikipedia.org/wiki/Meshtastic) funktioniert ähnlich, beide Systeme sind aber nicht miteinander kompatibel. Da das MeshCore-Netz in Berlin mit mehreren hundert Repeatern deutlich größer ist, ist es hier die bessere Wahl. Du brauchst dafür ein kleines Funkgerät, zum Beispiel einen Seeed Wio Tracker L1 Pro, das du mit der kostenlosen MeshCore-App auf dem Handy koppelst. Bei AliExpress kostet es etwa 45 € (rund zwei Wochen Lieferzeit), bei Amazon etwa 60 € (ein paar Tage). Ein einzelnes Gerät reicht in der Stadt etwa 0,5 bis 2 km weit, von einem hoch gelegenen Fenster aus weiter. Mehrere hundert feste Repeater leiten Nachrichten quer durch die Stadt weiter, sodass eine Nachricht auch über mehrere Stationen („Hops“) ihr Ziel erreichen kann. Weil manche Repeater mit Solarpanel und Akku laufen und andere am Stromnetz hängen, ist unklar, wie stabil das Netz bei einem Stromausfall bleibt. Solarbetriebene Repeater erkennst du auf der [MeshCore-Karte](https://map.meshcore.io/) meist an einem ☀️ oder „Solar“ im Namen. Im Dezember 2026 waren das etwa 70 der rund 490 Repeater rund um Berlin.<ul><li>Einstellungen für Berlin: Preset „EU/UK (Narrow)“ (869.618 MHz, 62.5 kHz, SF8, CR8). Stell die Region auf <code>de-bebb</code>, sonst ignorieren manche Repeater deine Nachrichten.<span class="old" lang="de"><b lang="en">Old:</b> Einstellungen für Berlin: Preset <del>"</del>EU/UK (Narrow)<del>"</del> (869.618 MHz, 62.5 kHz, SF8, CR8). Stell die Region auf <code>de-bebb</code>, sonst ignorieren manche Repeater deine Nachrichten.</span>
  - Einstellungen für Berlin: Preset "EU/UK (Narrow)" (869.618 MHz, 62.5 kHz, SF8, CR8). Stell die Region auf `de-bebb`, sonst ignorieren manche Repeater deine Nachrichten.
  - Nachrichten bleiben in der Region. Damit das Netz nicht überlastet wird, leiten Repeater nur Nachrichten aus der näheren Umgebung weiter, sodass eine Nachricht selbst dann kaum über Berlin und Brandenburg hinauskommt, wenn alle Repeater laufen.
  - Zum Testen: Schick `test` in den Kanal `#test`, dann antworten Berliner Bots mit dem Weg, den deine Nachricht genommen hat.
  - Nutze für deine eigene Gruppe Direktnachrichten oder einen privaten Kanal, denn Hashtag-Kanäle sind öffentlich.
  - Speichere App und Firmware offline ab und schalte automatische Updates aus, damit ein Update das Gerät nicht ausgerechnet dann lahmlegt, wenn du es brauchst.
  - Schau dir [live](https://analyzer.meshcorenetz.de/#map) an, wie die Nachrichten durchs Netz wandern.
- **Bitchat** (kostenlose App für iPhone und Android) sendet Nachrichten per Bluetooth von Handy zu Handy. Jedes Handy, auf dem die App läuft, leitet Nachrichten weiter, sodass du damit ein Haus oder ein paar Straßen weit kommst, und dort, wo viele die App nutzen, noch weiter. Installier sie, bevor du sie brauchst.
- **Briar** (kostenlos, nur für Android) funktioniert ähnlich über Bluetooth und WLAN und ist gut abgesichert.

## Strom ohne Netz {#strom}

- **Balkonkraftwerk:** Es besteht aus zwei Solarmodulen und einem kleinen Wechselrichter für die normale Steckdose und kostet neu etwa 200 bis 350 €. Auf einem sonnigen Balkon ohne Schatten sparst du damit grob 70 bis 120 € Stromkosten im Jahr, sodass sich die Anschaffung nach ein paar Jahren rechnet. Als Mieter hast du seit 2024 ein Recht darauf, frag aber vorher deinen Vermieter und melde die Anlage kostenlos online im Marktstammdatenregister an.
- **Der Haken:** Bei einem Stromausfall schaltet sich der Wechselrichter aus gesetzlichen Gründen ab, deshalb liefert das Balkonkraftwerk allein dann keinen Strom.
- **Im Stromausfall:** Du trennst ein Solarmodul vom Wechselrichter und schließt es an eine Powerstation an (z. B. Jackery, EcoFlow, Anker oder ähnliche). Prüf vorher den Solareingang: Balkonmodule liefern etwa 37 bis 50 Volt, die Powerstation muss also bis rund 60 V vertragen. Viele Geräte ab 500 Wh schaffen das, kleinere oft nur bis 28 V. Manche Balkonspeicher haben auch eine Notstromsteckdose, die ohne Stromnetz funktioniert.
- **Der Akku:** Eine Powerstation mit 500 bis 1.000 Wh kostet etwa 300 bis 500 €. Achte auf einen LiFePO4-Akku (Lithium-Eisenphosphat). Diese Akkus halten Tausende Ladezyklen, ungefähr zehn Jahre, und fangen deutlich seltener Feuer als andere Lithium-Akkus.
- **Das Kabel nach drinnen:** Eine flache Fensterdurchführung (etwa 10 bis 20 €) passt durch geschlossene Fenster oder Balkontüren, ohne dass du bohren musst. So kann die Powerstation drinnen im Warmen stehen, denn LiFePO4-Akkus lassen sich unter null Grad nicht laden.
- **Winter:** Im Dezember liefert ein Modul nur etwa ein Zehntel so viel Strom wie im Sommer. Lade die Powerstation deshalb an der Steckdose, solange das geht.

## Wikipedia offline {#wikipedia}

Installier die kostenlose [Kiwix-App](src:kiwix-apps) und lade in der App oder über [library.kiwix.org](src:kiwix-library) „Wikipedia medicine“ (etwa 1 GB, nur Text) oder die meistgelesenen Wikipedia-Artikel (etwa 2,6 GB) herunter. Beide sind auf Englisch und funktionieren ohne Internet.

## Kartendaten {#daten}

- [Straßenbrunnen für Karten-Apps](src:pumps-gpx) (GPX, {{size:berlin/notbrunnen_hand_pumps.gpx}}): für Organic Maps, OsmAnd und ähnliche Apps. © OpenStreetMap-Mitwirkende, ODbL.
- [Straßenbrunnen als Tabelle](src:pumps-csv) (CSV): Export aus OpenStreetMap, November 2026.
- [Katastrophenschutz-Leuchttürme als Tabelle](src:kat-csv) (CSV): die Liste des Berliner Senats mit Katastrophenschutz-Leuchttürmen und Infopunkten, November 2026.
- Feuerwachen und Polizeiabschnitte kommen aus den offenen Daten des Landes Berlin ([daten.berlin.de](https://daten.berlin.de)): die 37 ständig besetzten Feuerwachen der Berliner Feuerwehr und die 37 Abschnitte der Polizei Berlin, alle rund um die Uhr geöffnet. Die Wachen der Freiwilligen Feuerwehr sind eine eigene Ebene, zuerst ausgeschaltet und nie auf dem Notfallblatt, weil dort erst jemand ist, wenn die Freiwilligen alarmiert sind. Rettungswachen fehlen mit Absicht. Außerdem zeigt die Karte die Kühlen Räume des Landes für Sommerhitze (eine Ebene, die zuerst ausgeschaltet ist; sie öffnen nur in der Hitzesaison).

## Lizenzen {#lizenzen}

- [Herkunft und Lizenz jeder Datei](src:rights) (auf Englisch)
- [Leaflet-Lizenz](src:leaflet) (Leaflet ist die Software für die Karte)
- [Lizenzen von pdf-lib und html2canvas](src:pdf-libs) (damit erstellt die Karte das PDF-Notfallblatt, auf Englisch)

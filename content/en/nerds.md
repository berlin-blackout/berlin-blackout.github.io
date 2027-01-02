---
title: "More, for the nerdy"
short: More
checked: 2026-12-07
---

<p class="lead">Extra material for people who want to go further. You don't need any of it for the basics on the [front page](./).</p>

## Communicating without internet {#comms}

When mobile networks and internet fail, these still work between people nearby. Set them up and test them now, with the people you'd want to reach.

- **[MeshCore](https://en.wikipedia.org/wiki/MeshCore)**: if you would need to stay in touch with someone in another part of the city during a blackout, for example elderly parents, consider MeshCore. It sends short text messages over radio, not voice: it is not a walkie-talkie. [Meshtastic](https://en.wikipedia.org/wiki/Meshtastic) is a similar but separate system, and the two can't talk to each other. Berlin's MeshCore network is much bigger, with several hundred repeaters, so MeshCore is the one to use here. You need a small radio, for example a Seeed Wio Tracker L1 Pro, paired with the free MeshCore app on your phone. It costs about €45 on AliExpress (about two weeks to arrive) or about €60 on Amazon (a couple of days). One radio reaches about 0.5-2 km in the city, further from a high window. Berlin has several hundred fixed repeaters, which relay messages across the city, so a message can take several "hops" before it reaches its recipient. Some repeaters run on solar panels and batteries, others on mains power, so it's not clear how well the network would hold up in a blackout. You can see which repeaters near you are solar on the [MeshCore map](https://map.meshcore.io/): they usually have a ☀️ or "solar" in their name. In December 2026 about 70 of the roughly 490 repeaters around Berlin did.
  - Berlin settings: preset "EU/UK (Narrow)" (869.618 MHz, 62.5 kHz, SF8, CR8). Set the region to `de-bebb`, or some repeaters ignore your messages.
  - Messages stay in the region. To avoid noise and overloading the network, repeaters only pass on messages from nearby regions, so even with every repeater running, a message won't get much beyond Berlin and Brandenburg.
  - Test: send `test` in the `#test` channel; Berlin bots reply with the route your message took.
  - For your own group, use direct messages or a private channel; hashtag channels are public.
  - Save the app and firmware offline and turn off auto-update, so an update can't break it when you need it.
  - See the messages fly around [live](https://analyzer.meshcorenetz.de/#map).
- **Bitchat** (free app, iPhone and Android) sends messages over Bluetooth from phone to phone. Every phone running it passes messages on, so it reaches a building or a few streets, further where many people use it. Install it before you need it.
- **Briar** (free, Android only) does the same over Bluetooth and Wi-Fi, with good security.

## Power without the grid {#power}

- **A balcony solar kit** (Balkonkraftwerk) is two panels and a small inverter that plugs into a normal socket, about €200-350 new. On a sunny balcony without shade it saves roughly €70-120 a year on your bill, so it pays for itself in a few years. Tenants have had a right to one since 2024, but ask your landlord first, and register it online in the Marktstammdatenregister (free).
- **The catch:** in a blackout the inverter switches itself off, by law, so the kit alone gives you no power when the grid is down.
- **For a blackout,** unplug one panel from the inverter and connect it to a portable power station (Jackery, EcoFlow, Anker and similar). Check the station's solar input first: balcony panels give about 37-50 volts, so it needs an input that takes up to about 60 V. Many stations of 500 Wh and up do; small ones often take only up to 28 V. Some balcony batteries also have an emergency socket that works without the grid.
- **The battery:** a power station of 500-1,000 Wh costs about €300-500. Pick one with a LiFePO4 (lithium iron phosphate) battery: they last thousands of charges, roughly ten years, and are far less likely to catch fire than other lithium batteries.
- **Getting the cable inside:** a flat window cable (Fensterdurchführung, about €10-20) goes through a closed window or balcony door, so you don't need to drill any holes. The power station can then stay inside in the warm, which matters because LiFePO4 batteries won't charge below freezing.
- **Winter:** in December a panel makes only about a tenth of its summer output, so keep the station charged from the socket while you can.

## Offline Wikipedia {#wikipedia}

Install the free [Kiwix app](src:kiwix-apps). In the app, or at [library.kiwix.org](src:kiwix-library), download "Wikipedia medicine" (about 1 GB, text only) or the most-read Wikipedia articles (about 2.6 GB). They work without internet.

## Map data {#data}

- [Street pumps for map apps](src:pumps-gpx) (GPX, {{size:berlin/notbrunnen_hand_pumps.gpx}}): for Organic Maps, OsmAnd and similar apps. © OpenStreetMap contributors, ODbL.
- [Street pumps as a table](src:pumps-csv) (CSV): OpenStreetMap export, November 2026.
- [Emergency centres as a table](src:kat-csv) (CSV): the Berlin Senate's list of Katastrophenschutz-Leuchttürme and info points, November 2026.
- Fire stations and police stations come from the State of Berlin's open data ([daten.berlin.de](https://daten.berlin.de)): the Berliner Feuerwehr's 37 staffed fire stations and the Polizei Berlin's 37 police stations, all open around the clock. Volunteer brigade stations are a separate layer, off by default, and never on the sheet: nobody is there until the volunteers are called out. Ambulance stations are left out. The map also has the city's cool rooms for summer heat (a layer that is off by default; they open only in the heat season).

## Licences {#licences}

- [Where every file comes from, and its licence](src:rights)
- [Leaflet licence](src:leaflet) (the map is drawn with Leaflet)
- [pdf-lib and html2canvas licences](src:pdf-libs) (the map uses them to make your sheet as a PDF)

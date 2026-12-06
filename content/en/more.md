---
title: "More, for the nerdy"
short: More
checked: 2026-12-06
---

<p class="lead">Extra material for people who want to go further. You don't need any of it for the basics on the [front page](index.html).</p>

## Radio frequencies {#radio}

- [Berlin radio frequencies, winter 2026-27](src:radio) (PDF, 2 pages): the full FM dial, plus shortwave and medium wave stations and times for news from outside Berlin.

## Talking without internet {#comms}

When mobile networks and internet fail, these still work between people nearby. Set them up and test them now, with the people you'd want to reach.

- **MeshCore** sends short text messages over radio, not voice: it is not a walkie-talkie. You need a small radio (about €35-50, for example a Seeed Wio Tracker L1 Pro) paired with the free MeshCore app on your phone. One radio reaches about 0.5-2 km in the city, further from a high window. Berlin has several hundred fixed repeaters, which carry messages across the city, but in a long blackout those without batteries switch off, so expect contact within your area.
  - Berlin settings: preset "EU/UK (Narrow)" (869.618 MHz, 62.5 kHz, SF8, CR8). Set the region to `de-bebb`, or some repeaters ignore your messages.
  - Test: send `test` in the `#test` channel; Berlin bots reply with the route your message took.
  - For your own group, use direct messages or a private channel; hashtag channels are public.
  - Save the app and firmware offline and turn off auto-update, so an update can't break it when you need it.
  - See the network live: [Berlin coverage map](https://ber.meshmapper.net/), [Berlin messages](https://analyzer.letsmesh.net/packets?region=BER). Ask questions on the [Berlin mesh forum](https://forum.chaosmesh.net/); meetups are at c-base.
- **Bitchat** (free app, iPhone and Android) sends messages over Bluetooth from phone to phone. Every phone running it passes messages on, so it reaches a building or a few streets, further where many people use it. Install it before you need it.
- **Briar** (free, Android only) does the same over Bluetooth and Wi-Fi, with good security.
- **PMR446 walkie-talkies** (about €30-50 a pair, no licence needed) do voice, over a few hundred metres to a couple of kilometres. The simplest choice for staying in touch on a supply run.

## Official guides {#guides}

The ones marked "copy here" are stored on this site. The others don't allow copies, so download them from the publisher.

| File | What it is for |
|---|---|
| [BBK: Planning ahead for crises and disasters](src:bbk) (PDF, about 6 MB, publisher only) | The German government's guide to preparing, with checklists on pages 34-35. English. |
| [BBK: Stromausfall, Vorsorge und Selbsthilfe](src:bbk-de) (PDF, about 0.7 MB, publisher only) | The same office's guide to power cuts. German. |
| [BBK: Medicine cabinet](src:bbk-meds) (web page, publisher only) | What medicines and first aid supplies to keep at home. |
| [FEMA: Power outage sheet](src:fema-outage) (PDF, {{size:downloads/FEMA_Power_Outage_sheet.pdf}}, copy here) | One US page on what to do before, during and after a power cut. |
| [FEMA: Are You Ready?](src:fema-ready) (PDF, {{size:downloads/FEMA_Are_You_Ready_2020.pdf}}, copy here) | A general US preparedness guide. |
| [CDC: Make water safe](src:cdc-water) (PDF, {{size:downloads/CDC_Make_Water_Safe_During_Emergency.pdf}}, copy here) | Boiling, disinfecting and filtering water. 1 page. |
| [CDC: Carbon monoxide poisoning](src:cdc-co) (PDF, {{size:downloads/CDC_Carbon_Monoxide_Fact_Sheet.pdf}}, copy here) | Signs of CO poisoning and how to prevent it. 1 page. |
| [FoodSafety.gov: Food during a power outage](src:food-charts) (PDF, {{size:downloads/FoodSafetyGov_Food_Safety_During_Power_Outage.pdf}}, copy here) | Charts of which fridge and freezer foods to keep or throw out. |
| [FDA: Insulin in an emergency](src:fda-insulin) (PDF, {{size:downloads/FDA_Insulin_Storage_and_Switching.pdf}}, copy here) | How long insulin keeps without a fridge, and switching products. |
| [Twin bucket emergency toilet](src:twin-bucket) (PDF, {{size:downloads/RDPO_Twin_Bucket_Emergency_Toilet.pdf}}, copy here) | How to make a toilet from two buckets. 1 page. |
| [WHO: Doing What Matters in Times of Stress](src:who-dwm) (PDF, {{size:downloads/WHO_Doing_What_Matters_2020.pdf}}, copy here) | An illustrated guide with short exercises for stress. |
| [CDC: Emergency kit for people with disabilities](src:cdc-disab) (web page, publisher only) | Planning for medical devices, mobility and care needs. |
| [ERC: Guidelines for Everyone](src:erc) (PDF, about 17 MB, publisher only) | CPR and first aid for anyone, from the European Resuscitation Council. |
| [Hesperian: Where There Is No Doctor and Where There Is No Dentist](src:wtnd) (chapter PDFs, publisher only) | Illness and injury when a doctor is hard to reach. |
| [MSF: Essential Drugs](src:msf) (PDF, about 3 MB, publisher only) | Medicines and doses. A reference for health workers. |
| [AKFS: survey after the January 2026 blackout](src:akfs) (PDF, about 5 MB, publisher only) | The full report behind the case study. German. |

US government agencies (CDC, FDA, FEMA, FoodSafety.gov) do not endorse this site, and their documents are free on their own websites.

## Offline Wikipedia {#wikipedia}

Install the free [Kiwix app](src:kiwix-apps). In the app, or at [library.kiwix.org](src:kiwix-library), download "Wikipedia medicine" (about 1 GB, text only) or the most-read Wikipedia articles (about 2.6 GB). They work without internet.

## Map data {#data}

- [Street pumps for map apps](src:pumps-gpx) (GPX, {{size:berlin/notbrunnen_hand_pumps.gpx}}): for Organic Maps, OsmAnd and similar apps. © OpenStreetMap contributors, ODbL.
- [Street pumps as a table](src:pumps-csv) (CSV): OpenStreetMap export, November 2026.
- [Emergency centres as a table](src:kat-csv) (CSV): the Berlin Senate's list of Katastrophenschutz-Leuchttürme and info points, November 2026.

## Licences {#licences}

- [Where every file comes from, and its licence](src:rights)
- [Leaflet licence](src:leaflet) (the map is drawn with Leaflet)

## How this site is built {#build}

The text is Markdown in `content/en/`, turned into these pages and the PDFs by `build.py`; the download for phones is built from `content/pack.txt` on every change. Details in the [README on GitHub](https://github.com/blackout-berlin/blackout-berlin.github.io#readme).

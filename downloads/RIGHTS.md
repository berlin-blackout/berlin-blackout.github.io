# Files offered for download: sources and licences

Every file in this folder is listed here with where it came from and why we may share it. Checked 6 December 2026. A third-party file is copied here only when its licence clearly allows sharing; otherwise the site links to the publisher. Third-party files are linked from the "More, for the nerdy" page (`nerds.html`) and are also in the downloads for phones (`content/pack.txt`, and `content/pack-de.txt` for the German one), together with our own sheets, the map, this list and the licence texts in its `licences/` folder.

## Our own files

Written for this site with an AI model (Claude), December 2026. Print them and pass them on freely. Sources are named on each sheet.

| File | What it is |
|---|---|
| `blackout-print-sheet.pdf` | One file to print: emergency numbers and radio stations (`content/en/print/_numbers.md`), the first 48 hours (`first-48-hours.md`) and making water safe (`making-water-safe.md`), all in `content/en/print/`. Built by `build.py pdfs`. |
| `case-study-jan-2026.pdf` | Berlin, January 2026: what a five-day blackout was like. Built from `content/en/print/case-study-jan-2026.md`. Summarises the AKFS survey (linked below). |
| `notfallblatt-stromausfall.pdf` | German version of `blackout-print-sheet.pdf`, built by `build.py pdfs` from `content/de/print/`. |
| `stromausfall-januar-2026.pdf` | German version of `case-study-jan-2026.pdf`, built from `content/de/print/case-study-jan-2026.md`. |
| `RIGHTS.md` | This list; in the download for phones as `licences/where-each-file-comes-from.md`. |
| `berlin-radio-frequencies-winter-2026-27.pdf` | Berlin radio frequencies, winter 2026-27. Its sources are listed on the card. |

The map in `../berlin/` uses OpenStreetMap data, © OpenStreetMap contributors, under the [ODbL](https://opendatacommons.org/licenses/odbl/), and the Berlin Senate's public list of emergency centres. `notbrunnen_osm.csv` and `notbrunnen_hand_pumps.gpx` are OpenStreetMap data under the ODbL. The map is drawn with Leaflet 1.9.4, © 2010-2023 Volodymyr Agafonkin and © 2010-2011 CloudMade, under the BSD 2-clause licence; its full licence text and disclaimer are in `../berlin/LEAFLET-LICENSE.txt`, next to the map, and in `licences/leaflet-licence.txt` inside the download for phones. On the website the map can also save the custom emergency sheet as a PDF, made on the device with `pdf-lib-1.17.1.min.js` (pdf-lib, © 2019 Andrew Dillon, MIT licence, including pako, MIT) and `html2canvas-1.4.1.min.js` (html2canvas, © 2012-2022 Niklas von Hertzen, MIT licence), unchanged copies in `../berlin/vendor/` with their licence texts in `../berlin/vendor/LICENSES.txt`; they are not in the download for phones.

## BBK brochures

| File | Source and terms |
|---|---|
| `BBK_Planning_Ahead_for_Crises_EN.pdf` | Bundesamt für Bevölkerungsschutz und Katastrophenhilfe (BBK), "Planning ahead for crises and disasters", English edition, https://www.bbk.bund.de . © BBK. A free public information brochure, not for sale. Included without a separate licence; removed on request. |
| `BBK_Stromausfall_Vorsorge_DE.pdf` | BBK, "Stromausfall: Vorsorge und Selbsthilfe", 2026, https://www.bbk.bund.de . © BBK; cover photo © Claire Hughes/BBK. Free public information brochure, not for sale. Included without a separate licence; removed on request. |
| `BBK_Medicine_Cabinet_EN.pdf` | BBK web page "Medicine cabinet" (English), printed November 2026, https://www.bbk.bund.de . © BBK. Free public information. Included without a separate licence; removed on request. |

## Other guides included in the download

| File | Source and terms |
|---|---|
| `ERC_Guidelines_for_Everyone_2025.pdf` | European Resuscitation Council, "Guidelines for Everyone", 2025, https://www.erc.edu . © ERC. Included without a separate licence; removed on request. |
| `Where_There_Is_No_Doctor_2025.pdf` | Hesperian Health Guides, "Where There Is No Doctor", 2025, https://hesperian.org . © Hesperian. Included without a separate licence; removed on request. |
| `AKFS_January_2026_Survey_Summary_DE.pdf` | Schulze, Merkes, Zimmermann, Voss (2026), AKFS / Katastrophenforschungsstelle, FU Berlin, summary of the resident survey after the January 2026 blackout. Zenodo lists CC BY 4.0; the PDF says all rights reserved. Credited here; removed on request. |

## Third-party files copied here

| File | Source | Licence and attribution |
|---|---|---|
| `FEMA_Power_Outage_sheet.pdf` | FEMA, "Be prepared for a power outage", V-1008, Dec 2023. Copy from https://www.cpp.edu/em/documents/power-outage-safety-tips-readygov-pdf.pdf | US federal government work, not subject to copyright in the US. FEMA says Ready campaign materials may be reproduced. Source: FEMA / Ready.gov. |
| `CDC_Make_Water_Safe_During_Emergency.pdf` | CDC, "Make water safe during an emergency", 2022. https://www.cdc.gov/water-emergency/media/pdfs/make-water-safe-during-emergency-p.pdf | US federal government work; CDC says most of its material is public domain and may be reproduced with credit. Unchanged copy. Source: CDC. |
| `CDC_Carbon_Monoxide_Fact_Sheet.pdf` | CDC, carbon monoxide poisoning fact sheet, 2012. https://www.cdc.gov/carbon-monoxide/media/pdfs/Flyer_Danger.pdf | US federal government work, as above. No third-party photos. Unchanged copy. Source: CDC. |
| `FoodSafetyGov_Food_Safety_During_Power_Outage.pdf` | FoodSafety.gov (US Department of Health and Human Services), "Food safety during a power outage" charts, 2024, web page saved as PDF. https://www.foodsafety.gov/food-safety-charts/food-safety-during-power-outage | US federal government work. Contains only text, tables and the site banner. Source: FoodSafety.gov / HHS. |
| `FDA_Insulin_Storage_and_Switching.pdf` | US FDA, "Information regarding insulin storage and switching between products in an emergency", web page saved as PDF, 2026. https://www.fda.gov/drugs/emergency-preparedness-drugs/information-regarding-insulin-storage-and-switching-between-products-emergency | US federal government work. Text only. Source: US FDA. |
| `RDPO_Twin_Bucket_Emergency_Toilet.pdf` | Regional Disaster Preparedness Organization (RDPO) of the Portland Metropolitan Region, "Emergency toilet: twin bucket system" flyer, 2020. https://www.publicalerts.org/toilet | PublicAlerts' "Reproduction of materials" terms allow non-commercial use with credit. Credit: Produced by the Regional Disaster Preparedness Organization (RDPO) of the Portland Metropolitan Region, with funding from the US Department of Homeland Security's Urban Areas Security Initiative grant program. Unchanged copy; shared here without charge. |

US government agencies (CDC, FDA, FEMA, HHS) do not endorse this site or its advice. Their documents are free on their own websites, which may have newer versions.

## Linked only, not copied

| Document | Why only a link |
|---|---|
| Hesperian, Where There Is No Doctor and Where There Is No Dentist | Hesperian needs written permission for digital distribution. |
| European Resuscitation Council, Guidelines 2025 for Everyone | Permission required. |
| MSF, Essential Drugs | Permission required. |
| WHO, Psychological first aid (2011) | No open licence is shown on its WHO page. |
| CDC, emergency kit and plan for people with disabilities; CDC, keep food safe after a disaster | CDC web pages that include photos which may come from stock libraries; CDC says such images can have restricted use. |
| AKFS / FU Berlin, survey after the January 2026 blackout (full report and summary) | Unclear: the Zenodo record (doi:10.5281/zenodo.20284970) says CC BY 4.0, but the PDF itself says "Alle Rechte vorbehalten". Linked to Zenodo until that is settled. |
| Wikipedia and Appropedia articles | Free licence (CC BY-SA), but the printed copies included images with their own licences that we did not check one by one. Linked online; offline Wikipedia comes through the Kiwix app. |
| Encyclopedia of Knots | Left out: no clear source or licence. |

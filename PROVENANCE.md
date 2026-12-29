# Provenance

`raw/` is git-ignored. These checksums identify the files the data came from.
All files were downloaded on 28 December 2026.

| File | SHA-256 | Source |
|---|---|---|
| `raw/global_oc_index.xlsx` | `0bdfe8943de5a82bd4f709f92c91c596de5c60a192dca463bc722d88be7b55f5` | GI-TOC Global Organized Crime Index dataset, https://ocindex.net/assets/downloads/global_oc_index.xlsx |
| `raw/frontex_ibc.xlsx` | `629fea5dcb3412f810a5abd0afa88e30134ae233bd7df26e9203e4694fea909c` | Frontex, monthly detections of irregular border crossings, https://www.frontex.europa.eu/assets/Migratory_routes/2026/Monthly_detections_of_IBC_20261202.xlsx |
| `raw/srb_2021.pdf` | `3101bf4368fa69ad5813486123dd904807cd4d0ddd26bea3dfa1af2389683462` | Organized Crime Index, Serbia profile 2021, https://ocindex.net/assets/downloads/2021/english/ocindex_profile_serbia_2021.pdf |
| `raw/srb_2023.pdf` | `f6aa5fd46573a2b9ab6a0754c2c59c00cd5e412221613bc62182274b805b68e2` | Same, 2023 |
| `raw/srb_2025.pdf` | `08cd3f1ac6e873740819c655e640a455e4413efc7309ab05e9bb19dc3360e4e7` | Same, 2025 |

## Hand-entered data

- **`data/tip.csv`, `data/tip_profiles.csv`, `data/flows.csv`, `data/victims.csv`** come from
  the US State Department *Trafficking in Persons* reports on Serbia.
  - All 25 reports, 2001–2025, were read in full. Thirteen came through ecoi.net (2010, 2011, 2013,
    2014, 2016, 2018–2025). state.gov refuses scripts, so the other twelve (2001–2009, 2012, 2015,
    2017) were read from Wayback Machine copies of the State Department pages. The Serbia sections
    are kept in `raw/tip_sections/`.
  - Until 2002 the reports cover the Federal Republic of Yugoslavia; 2003–2006, Serbia and
    Montenegro (2004 includes Kosovo). Their lines are drawn from Serbia.
  - The trafficking profiles are quoted verbatim: the opening paragraph of each report. They are
    US government work, in the public domain.
  - Reading the reports corrected two tiers that had come from search extracts: 2001 is Tier 3
    (none was shown), 2006 is Tier 2 (not Watch List).
  - Routes through Serbia are written `origins>onward destinations` in `data/flows.csv` and drawn
    origin → Serbia → onward (dashed). Where no onward destination is named, the line ends in a
    short arrow "towards the EU".
- **US human rights reports** (State Department *Country Reports on Human Rights Practices*, read in full
  from Wayback Machine copies, text in `raw/hrr/`): the reports for 1994–1998 do not mention trafficking
  (each says forced labor "is not known to occur"); the 1993 report could not be found. The 1999 report is
  the first to name it; 1999 and 2000 lines are drawn as other-source lines (`basis` = `study`, with the
  report as source).
  - 1999: the report names Russia and Ukraine as origins and Bosnia as an onward destination in the same
    paragraph without linking them; the route Russia/Ukraine → Serbia → Bosnia joins them. "Other parts of
    Europe" is drawn as Europe.
  - 2000: the report does not say whether the women sent to Italy, Greece, Germany, the Netherlands and
    France are Serbian; they are drawn as Serbians, since the paragraph is about Serbia as a source.
    Kosovo and Western Europe as onward destinations, and China as an origin, come from its Montenegro section.
- **Studies** (`basis` = `study` in `data/flows.csv`, and events of kind `report` by "Study"):
  - IOM, *Victims of Trafficking in the Balkans* (2001), read in full: routes through Serbia
    about 2000, and Yugoslav citizens (many from Kosovo) recognized as victims abroad in 1999–2000.
  - Mavris, *Human smugglers and social networks* (UNHCR working paper 72, 2002), read in full:
    smuggling of Chinese and Iraqi nationals through Belgrade (2000–2001) and of Turkish Kurds via
    Romania and Yugoslavia (2002); Kosovo refugees smuggled to Italy (1999, an event, not a line).
  - Victimology Society of Serbia and OSCE, *Trafficking in People in Serbia* (2004), read in part:
    the 1990s account (including Nikolić-Ristanović's 1999 study) and case totals that have no
    years, shown as events, never as a series.
- **`data/icmpd.csv`** comes from the Serbia (FR Yugoslavia, then Serbia and Montenegro) chapters of the ICMPD
  *Yearbook on Illegal Migration, Human Smuggling and Trafficking in Central and Eastern Europe* (editions 2001, 2002,
  2003, 2005, 2006, 2008 and 2009; sources and pages in `data/icmpd_editions.csv`, text in `raw/icmpd/`). The figures
  are the Ministry of Interior's: foreigners caught crossing the border illegally, per year, with the top
  nationalities. They count people caught inside Serbia, not detections on the whole route, so they are never added
  to Frontex's; the map uses them only before 2009, and the chart draws them pale.
  - The series starts in 2000: the 2001 edition, the first with Yugoslav data, gives 2000 and 2001 only.
  - Each year uses the edition published closest to it. The 2003 edition repeats "Macedonia" in fifth place for 2001
    (49) and 2002 (55), where the 2001 and 2002 editions name Armenia and Burma; the earlier editions are used.
    The 2002 edition's 2001 total (1,259) differs from the 2001 and 2003 editions (1,278); 1,278 is used.
  - The 2006 edition repeats the 2004 nationality table under 2005; the 2005 edition is used for 2004–2005.
  - The 2004 edition could not be retrieved; the 2003 and 2005 editions cover its years.
  - 2004–2005 exclude Serbia-Montenegro's own citizens; 2006–2009 count foreigners only.
  - The 2001 edition also gives context not drawn: about 8,000 Chinese nationals used Yugoslavia as a transit route in
    2000, and about 2,000 legal actions and removals were taken against Eastern European women in 2000 (1,018 in 2001).
- **`data/events.csv`** has one row for each intervention or piece of context, each with its sources.
  Dates are given only as precisely as the source gives them.
- **`data/places.csv`** gives a map position to regions the reports name only as regions.

## Serbian translation and narration

- **Translations** (`i18n-sr.js`, `data/events_sr.csv`, `data/tip_profiles_sr.csv`,
  `data/narration.csv`) are the agent's own, from the English text. They have not
  been checked by a native speaker. The US report profiles are translations of
  the quoted text; the page shows the English original under each one.
- **Country names** in Serbian come from the Unicode CLDR (through `Intl.DisplayNames`,
  sr-Latn), with a few fixes by hand. `data/names_sr.csv` records which.
- **Voices:** macOS *Ava (Premium)* for English and *Lana* for Serbian, through
  `tools/narrate.py`. The narration text states only what the data and sources here show.

## Gaps

- **Organized Crime Index:** three editions only, 2021, 2023 and 2025. There are no scores
  before 2021. The chart draws straight lines between editions and labels them as such.
- **US reports:**
  - None exist on Serbia before 2001. Before 2001 the map shows only the study routes of 2000.
  - Some reports name no places for a direction (2002–2003 name no destinations for Serbian
    victims; 2012 none abroad). The map draws only what each report names.
  - The 2026 report is not out yet.
- **The 1990s:** no yearly data on trafficking or smuggling exists. Serbia had no trafficking law
  until 2003 and no counter-trafficking programs until 2000–2002; IOM found victim data for Serbia
  "almost non-existent" in 2001. Press estimates (CBS News on Kosovo in 1999, the BBC on Chinese
  migrants in Belgrade in 2001) are quoted as estimates, never charted.
- **Frontex:** data start in 2009, and 2026 runs only to October. In 2015, 73% of detections
  have no nationality recorded.
- **Victims identified:** figures come from the US reports. UNODC's own figures could not be
  downloaded.
- **Flows:** a line means a report names the place. It does not show how many people went there.
- **Middle East:** the reports name Turkey as a destination for Serbian women in sex
  trafficking (2018–2022), and the UAE for forced labor of Serbian men (2013–2025). None of
  them names a Gulf state for sexual exploitation. No report before 2001 exists.

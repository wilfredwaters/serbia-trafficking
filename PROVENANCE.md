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
  - Thirteen reports were read in full, through ecoi.net: 2010, 2011, 2013, 2014, 2016, and 2018–2025.
  - The trafficking profiles are quoted verbatim. They are US government work, in the public domain.
  - The tiers for 2004–2007 and 2017 come from search extracts. They are marked `snippet`
    and drawn hollow on the chart.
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
  - None exist on Serbia before 2001.
  - The 2001–2009, 2012, 2015 and 2017 reports were blocked to automated fetching.
    The map draws no trafficking flows for those years.
  - The 2026 report is not out yet.
- **Frontex:** data start in 2009, and 2026 runs only to October. In 2015, 73% of detections
  have no nationality recorded.
- **Victims identified:** figures come from the US reports. UNODC's own figures could not be
  downloaded.
- **Flows:** a line means a report names the place. It does not show how many people went there.
- **Middle East:** the reports read name Turkey as a destination for Serbian women in sex
  trafficking (2018–2022), and the UAE for forced labor of Serbian men (2013–2025). None of
  them names a Gulf state for sexual exploitation. The 1990s and 2000s are not covered by any
  report read.

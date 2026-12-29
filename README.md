# Smuggled and Trafficked: Serbia, 1991–2026

An interactive chart and an animated flow map of human trafficking and human
smuggling in Serbia. They show scores, US report tiers, victims identified,
border crossings, and the places that reports name as origins and destinations.
They also mark what Serbia, the region, the EU, the UN and the US did about it.

## What it shows

- **Chart (top).** Lanes on one time axis, 1990–2026. The axis squeezes
  1990–2008 because there is little data for those years. The lanes are:
  - interventions and reports;
  - the Organized Crime Index scores, against a comparison of your choice;
  - the US trafficking tier;
  - the number of places the US reports name, out and in;
  - victims identified;
  - Frontex detections on the Western Balkan route.

  Shaded bands mark the wars, the UN sanctions and Kosovo.

  The chart is also the time control. Drag or click it to change the year, or
  use the arrow keys (Home and End jump to the ends).
- **Map (bottom).** Lines run from Serbia to each place the US report for that
  year names, 2001–2025: sex trafficking, forced labor, children, foreign victims
  found in Serbia, routes through Serbia, and migrants at risk. Smuggling lines show the nationalities of the
  people Frontex detected, with width by count; before 2009, the foreigners Serbian
  police caught crossing into or through Serbia (ICMPD yearbooks).
  - Routes **through** Serbia (purple; smuggling in blue) run origin → Serbia →
    onward, the onward leg dashed; with no named destination, a short arrow
    "towards the EU".
  - Lines from studies (IOM 2001, Mavris 2002) are thinner and cite the study.
  - Use **All flows / Serbians / Into Serbia / Through Serbia** to filter by whose
    movement it is: Serbians abroad or within Serbia, foreigners exploited in
    Serbia, or people taken or smuggled through it (with Frontex and migrants at
    risk). The chart and the caption follow.
  - Press **Play** to animate the flows year by year.
- **Full screen (⛶).** Shows only the chart and the map, with a divider to drag
  between them. Browsers that support it go to real full screen. iPhone Safari
  does not, so there the page hides both panels instead. Esc or ✕ leaves.
- **Map controls** start folded behind one button.
- **Key (on the map).** One chip per color: smuggling, sex trafficking and forced
  labor abroad, foreign victims in Serbia, credible allegations, sex trafficking
  and children within Serbia, migrants at risk. Each shows how many lines it has
  that year. Tap a chip to hide or show it, or use *Show all / none* and then tap
  the one you want. It starts folded on a phone or a short map; the map fits below
  it, so it never covers Serbia.
- **Labels** try spots next to their point, then further out with a leader line.
  They keep clear of the panels on the map, the arrowheads at Serbia and each
  other; a label with no room is left off.
- **The story.** *Play the story* on the opening screen runs 1991 to 2026 with
  a voice, in about six minutes in English and seven in Serbian. The voice sets
  the pace: each year waits for its line. 🔊 turns the voice off, and the lines
  then stay on screen long enough to read. The four parts on the opening screen
  start the story at 1991, 2001, 2015 or 2020. It ends on a screen of six
  numbers.
- **English and Serbian.** The blue button switches the language. Serbian
  shows the US report profiles in translation, with the English original
  folded below.
- **Search.** One box finds events, countries, reports and narration lines. A
  narration result plays the story from that line.
- **⏮ ⏭** step back and forth through the story's narrated stops; playing, the stop plays, paused, it shows its year and words.
- **App tutorial.** Eighteen steps through the controls.

## Data

Everything is in `data/*.csv`, edited by hand or written by `tools/import_raw.py`.
`PROVENANCE.md` lists each source, its checksum and the gaps.

## Build

    python3.13 tools/import_raw.py   # raw/*.xlsx -> data/ocindex.csv, data/frontex_wb.csv (needs openpyxl)
    python3 tools/build.py           # data/*.csv -> data.js, with checks
    python3 tools/narrate.py [ids]   # data/narration.csv -> audio/<lang>/<id>.mp3 (macOS say, Ava Premium and Lana voices, ffmpeg)
    python3 tools/ci/strings.py      # every string on the page has Serbian in i18n-sr.js
    python3 tests/test_build.py      # the build refuses bad rows

The page is static: `index.html` and `data.js`, with d3 7.9.0 and topojson-client
3.1.0 from jsDelivr (with SRI hashes). It also uses the vendored Natural Earth
borders (`countries-50m.json`, world-atlas 2.0.2) and the shared `dock.js`, `search.js`, `tour.js` and `i18n.js`.
The build stamps each local script with a hash (`name.js?v=…`), so a new
version is never served from cache.

The narration is in `data/narration.csv`, one row per line, in both languages.
If a line changes, run `tools/narrate.py` with its id, then the build.

To preview it locally, serve the folder and open it in a browser:

    python3 -m http.server 8765

"""Build data.js from the CSVs in data/, checking each one on the way.

    data/ocindex.csv      GI-TOC Organized Crime Index: trafficking and smuggling scores, 193 countries x 3 editions
    data/frontex_wb.csv   Frontex: Western Balkan route detections per year and nationality
    data/icmpd.csv        Serbian police, via the ICMPD yearbooks: foreigners caught crossing into or through Serbia
                          illegally, per year (Total) and top nationalities, 2000-2009; data/icmpd_editions.csv cites each
    data/tip.csv          US State Department trafficking report: Serbia's tier per report year
    data/victims.csv      victims the Serbian authorities identified, per year, as the US reports give them
    data/flows.csv        places each US report names: where Serbian victims are exploited, where foreign victims
                          in Serbia come from, exploitation within Serbia, migrants at risk, and routes through
                          Serbia ("origins>onward destinations"). basis "study" rows come from a study, cited in
                          the source column ("label|url"), not from a US report
    data/tip_profiles.csv each US report's trafficking profile, word for word (US government work, public domain)
    data/events.csv       context, interventions and reports shown on the chart
    data/places.csv       hand-placed regions and point overrides for the map
    data/events_sr.csv, data/tip_profiles_sr.csv, data/names_sr.csv   Serbian (Latin) for every event, report
                          profile and place name; the build fails on anything left untranslated
    data/narration.csv    the narrated story, one line per year where something changes, English and Serbian;
                          data/narration_dur.csv and audio/<lang>/<id>.mp3 come from tools/narrate.py

Usage: python3 tools/build.py    (exits non-zero with a message on the first bad row)
"""
import csv
import hashlib
import json
import pathlib
import re
import sys
from collections import defaultdict
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'

TIERS = {'1': 1, '2': 2, '2WL': 2.5, '3': 3}
BASES = ('read', 'snippet', 'search', 'named', 'alleged', 'study')
DIRS = ('out', 'in', 'within', 'migrants', 'through')
FORMS = ('sex', 'labor', 'children', 'any', 'smuggling')
KINDS = ('context', 'intervention', 'report')
AIMS = ('smuggling', 'trafficking', 'both')
FX_TOP = 12                       # nationalities drawn per year on the map; the rest are summed as "other"

# Names as the sources spell them -> the basemap's (world-atlas 50m) names.
TOPO = {
    'Antigua and Barbuda': 'Antigua and Barb.', 'Bosnia and Herzegovina': 'Bosnia and Herz.',
    'Central African Republic': 'Central African Rep.', 'Congo, Dem. Rep.': 'Dem. Rep. Congo', 'DR Congo': 'Dem. Rep. Congo',
    'Congo (Kinshasa)': 'Dem. Rep. Congo', 'Congo, Rep.': 'Congo', 'Congo (Brazzaville)': 'Congo',
    'Czech Republic': 'Czechia', 'Dominican Republic': 'Dominican Rep.', 'Equatorial Guinea': 'Eq. Guinea',
    'Eswatini': 'eSwatini', 'Swaziland': 'eSwatini', 'Korea, DPR': 'North Korea', 'Korea, Rep.': 'South Korea',
    'Marshall Islands': 'Marshall Is.', 'Micronesia (Federated States of)': 'Micronesia', 'North Macedonia': 'Macedonia',
    'Sao Tome and Principe': 'São Tomé and Principe', 'Solomon Islands': 'Solomon Is.', 'South Sudan': 'S. Sudan',
    'St. Kitts and Nevis': 'St. Kitts and Nevis', 'St. Lucia': 'Saint Lucia', 'United States': 'United States of America',
    "Lao People's Democratic Republic": 'Laos', 'Palestine^': 'Palestine', 'Kosovo*': 'Kosovo', 'Türkiye': 'Turkey',
    'Western Sahara': 'W. Sahara',
}
# The Index's own spelling drifts between editions ("Congo, Dem, Rep," in 2021): one spelling per country.
OC_FIX = [(re.compile(r'Dem, Rep,'), 'Dem. Rep.'), (re.compile(r'Rep,$'), 'Rep.'), (re.compile(r'^St, '), 'St. '), (re.compile(r'^eSwatini$'), 'Eswatini')]
FX_PLAIN = {'Kosovo*': 'Kosovo', 'Palestine^': 'Palestine', 'Türkiye': 'Turkey'}


def fail(msg):
    sys.exit(f'build.py: {msg}')


def rows(name):
    with open(DATA / name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def sources(cell, where):
    # "label|url ;; label|url" -> [[label, url], ...]; every source needs a link.
    out = []
    for part in cell.split(' ;; '):
        label, _, url = part.partition('|')
        if not url.startswith('https://'):
            fail(f'{where}: a source without a link: {label!r}')
        out.append([label.strip(), url.strip()])
    return out


def ocindex():
    by = defaultdict(dict)
    for n, r in enumerate(rows('ocindex.csv'), 2):
        name = r['country']
        for rx, to in OC_FIX:
            name = rx.sub(to, name)
        y = int(r['year'])
        ht, hs = float(r['trafficking']), float(r['smuggling'])
        if not (1 <= ht <= 10 and 1 <= hs <= 10):
            fail(f'ocindex.csv line {n}: score outside 1-10')
        c = by[name]
        c.setdefault('region', r['region'])
        c.setdefault('topo', TOPO.get(name, name))
        c[y] = [ht, hs]
    if len(by) != 193:
        fail(f'ocindex.csv: {len(by)} countries, expected 193')
    return {k: v for k, v in sorted(by.items())}


def frontex():
    per = defaultdict(list)
    for r in rows('frontex_wb.csv'):
        per[int(r['year'])].append((r['nationality'], int(r['detections'])))
    out = {}
    for y, lst in sorted(per.items()):
        lst.sort(key=lambda kv: -kv[1])
        known = [(FX_PLAIN.get(k, k), v) for k, v in lst if k not in ('Unknown', 'Stateless')]
        unknown = sum(v for k, v in lst if k in ('Unknown', 'Stateless'))
        top = known[:FX_TOP]
        out[y] = {'total': sum(v for _, v in lst), 'unknown': unknown,
                  'other': sum(v for _, v in known[FX_TOP:]),
                  'top': [[k, v, TOPO.get(k, k)] for k, v in top]}
    return out


def icmpd():
    eds = {r['edition']: [r['label'] + ', pp. ' + r['pages'], r['url']] for r in rows('icmpd_editions.csv')}
    out = {}
    for n, r in enumerate(rows('icmpd.csv'), 2):
        if r['edition'] not in eds:
            fail(f'icmpd.csv line {n}: unknown edition {r["edition"]}')
        y = out.setdefault(int(r['year']), {'total': None, 'top': [], 'source': eds[r['edition']]})
        if r['nationality'] == 'Total':
            y['total'] = int(r['caught'])
        else:
            y['top'].append([FX_PLAIN.get(r['nationality'], r['nationality']), int(r['caught']), TOPO.get(r['nationality'], r['nationality'])] + ([r['note']] if r['note'] else []))
    for y, v in out.items():
        if v['total'] is None or sum(t[1] for t in v['top']) > v['total']:
            fail(f'icmpd.csv: {y} needs a Total at least the sum of its nationalities')
        v['top'].sort(key=lambda t: -t[1])
    return dict(sorted(out.items()))


def tip():
    out = []
    for n, r in enumerate(rows('tip.csv'), 2):
        if r['tier'] not in TIERS or r['basis'] not in BASES:
            fail(f'tip.csv line {n}: bad tier or basis')
        sources(f"report|{r['url']}", f'tip.csv line {n}')
        out.append({'report': int(r['report']), 'tier': r['tier'], 'level': TIERS[r['tier']], 'basis': r['basis'],
                    'published': r['published'], 'covers': r['covers'], 'url': r['url'], 'note': r['note']})
    return out


def victims(reports):
    out = []
    for n, r in enumerate(rows('victims.csv'), 2):
        if int(r['report']) not in reports:
            fail(f'victims.csv line {n}: report {r["report"]} not in tip.csv')
        out.append({'year': int(r['year']), 'n': int(r['victims']), 'potential': int(r['potential']) if r['potential'] else None,
                    'report': int(r['report']), 'quote': r['quote']})
    return out


def flows(known, places):
    out = []
    for n, r in enumerate(rows('flows.csv'), 2):
        where = f'flows.csv line {n}'
        study = r['basis'] == 'study'
        if study != bool(r['source']):
            fail(f'{where}: a study row needs a source, and only a study row has one')
        if not study and int(r['report']) not in known:
            fail(f'{where}: no profile for report {r["report"]}')
        if r['dir'] not in DIRS or r['form'] not in FORMS or r['basis'] not in BASES:
            fail(f'{where}: bad dir, form or basis')
        src = sources(r['source'], where)[0] if study else None
        frm, _, onward = r['places'].partition('>')
        if (r['dir'] == 'through') != ('>' in r['places']):
            fail(f'{where}: a route through Serbia is written "origins>onward", and only such a route')
        to = [{'place': q, 'topo': TOPO.get(q, q), 'region': q in places and places[q]['kind'] != 'point'} for q in onward.split(';') if q]
        for p in frm.split(';'):
            f = {'report': int(r['report']), 'dir': r['dir'], 'form': r['form'], 'place': p,
                 'topo': TOPO.get(p, p), 'basis': r['basis'], 'region': p in places and places[p]['kind'] != 'point'}
            if r['dir'] == 'through':
                f['to'] = to
            if src:
                f['source'] = src
            out.append(f)
    return out


def events():
    out = []
    for n, r in enumerate(rows('events.csv'), 2):
        where = f'events.csv line {n}'
        if r['kind'] not in KINDS or r['aims'] not in AIMS or r['basis'] not in BASES:
            fail(f'{where}: bad kind, aims or basis')
        date.fromisoformat(r['date'])
        if r['end']:
            date.fromisoformat(r['end'])
        if r['short'].count(' ') > 30:
            fail(f'{where}: the pop-up text is over 30 words')
        out.append({k: r[k] for k in ('id', 'date', 'end', 'shown', 'kind', 'actor', 'aims', 'title', 'short', 'text', 'basis')}
                   | {'sources': sources(r['sources'], where)})
    return sorted(out, key=lambda e: e['date'])


def serbian(body):
    # Every event, profile and name the page can show has its Serbian; the build stops on the first gap.
    ev = {r['id']: r for r in rows('events_sr.csv')}
    for e in body['events']:
        r = ev.get(e['id'])
        if not r or not all(r[k].strip() for k in ('shown', 'title', 'short', 'text')):
            fail(f"events_sr.csv: no Serbian for event {e['id']}")
        e.update({'shown_sr': r['shown'], 'title_sr': r['title'], 'short_sr': r['short'], 'text_sr': r['text']})
    extra = set(ev) - {e['id'] for e in body['events']}
    if extra:
        fail(f'events_sr.csv: ids not in events.csv: {sorted(extra)}')
    prof = {int(r['report']): r['text'] for r in rows('tip_profiles_sr.csv')}
    if set(prof) != set(body['profiles']):
        fail(f"tip_profiles_sr.csv: reports differ from tip_profiles.csv: {sorted(set(prof) ^ set(body['profiles']))}")
    names = {r['en']: r['sr'] for r in rows('names_sr.csv')}
    used = set(body['oc']) | {f['place'] for f in body['flows']} | {t['place'] for f in body['flows'] for t in f.get('to', [])} | {n[0] for y in body['frontex'].values() for n in y['top']} | {n[0] for y in body['icmpd'].values() for n in y['top']}
    missing = sorted(used - set(names))
    if missing:
        fail(f'names_sr.csv: no Serbian for {missing}')
    return prof, {k: names[k] for k in sorted(used)}


def narration():
    # id -> {year, en: [text, seconds], sr: [text, seconds]}; every line voiced in both languages.
    dur = {(r['id'], r['lang']): float(r['s']) for r in rows('narration_dur.csv')}
    out = {}
    for n, r in enumerate(rows('narration.csv'), 2):
        y = int(r['year'])
        if not 1991 <= y <= 2026:
            fail(f'narration.csv line {n}: year {y} outside 1991-2026')
        out[r['id']] = {'year': y}
        for lang in ('en', 'sr'):
            if not r[lang].strip():
                fail(f'narration.csv line {n}: no {lang} text')
            if (r['id'], lang) not in dur or not (ROOT / 'audio' / lang / f"{r['id']}.mp3").exists():
                fail(f"narration.csv line {n}: {r['id']} not voiced in {lang}; run tools/narrate.py {r['id']}")
            out[r['id']][lang] = [r[lang], dur[(r['id'], lang)]]
    return out


def stamp():
    # index.html loads each local script as name.js?v=<first 8 of its SHA-256>: Pages caches for 10 minutes, and
    # mixed versions of the page and its scripts drop translations.
    page = (ROOT / 'index.html').read_text(encoding='utf-8')
    def ver(m):
        h = hashlib.sha256((ROOT / m.group(1)).read_bytes()).hexdigest()[:8]
        return f'<script src="{m.group(1)}?v={h}"></script>'
    new = re.sub(r'<script src="([\w-]+\.js)(?:\?v=\w+)?"></script>', ver, page)
    if new != page:
        (ROOT / 'index.html').write_text(new, encoding='utf-8')


def main():
    places = {r['name']: {'lat': float(r['lat']), 'lon': float(r['lon']), 'kind': r['kind'], 'note': r['note']} for r in rows('places.csv')}
    profiles = {int(r['report']): r['text'] for r in rows('tip_profiles.csv')}
    t = tip()
    body = {'oc': ocindex(), 'frontex': frontex(), 'icmpd': icmpd(), 'tip': t, 'victims': victims({x['report'] for x in t}),
            'flows': flows(profiles, places), 'profiles': profiles, 'events': events(), 'places': places}
    body['profiles_sr'], body['names_sr'] = serbian(body)
    body['narr'] = narration()
    js = '// Generated by tools/build.py from data/*.csv. Do not edit.\nwindow.DATA = ' + json.dumps(body, ensure_ascii=False, separators=(',', ':')) + ';\n'
    (ROOT / 'data.js').write_text(js, encoding='utf-8')
    stamp()
    fx = body['frontex']
    print(f"{len(body['oc'])} countries, {len(fx)} Frontex years ({min(fx)}-{max(fx)}), {len(body['icmpd'])} ICMPD years, {len(t)} US reports, "
          f"{len(body['victims'])} victim years, {len(body['flows'])} flow ends, {len(body['events'])} events, {len(body['narr'])} narrated lines")


main()

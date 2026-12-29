"""List every string the page translates, and fail on any without Serbian in i18n-sr.js.

    python3 tools/ci/strings.py          # prints missing keys; exit 1 if any
    python3 tools/ci/strings.py --all    # prints every key

Keys: L('...') and L("...") literals in index.html and tour-steps.js; the page's fixed text (text nodes, title,
aria-label, alt; whole inner HTML of data-l elements); layer labels and region and actor names the page passes to L().
"""
import csv
import html.parser
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
page = (ROOT / 'index.html').read_text(encoding='utf-8')
keys = set()
for src in (page, (ROOT / 'tour-steps.js').read_text(encoding='utf-8')):
    for m in re.finditer(r"""\bL\(\s*(['"])((?:\\.|(?!\1).)*)\1""", src):
        keys.add(m.group(2).replace("\\'", "'").replace('\\"', '"'))
    for m in re.finditer(r"""say:\s*(['"])((?:\\.|(?!\1).)*)\1""", src):
        keys.add(m.group(2).replace("\\'", "'"))
# ternaries inside L(): L(a ? 'x' : 'y'), and the label/cat lists passed through L() later
for m in re.finditer(r"""L\([^()]*?\?\s*'([^']*)'\s*:\s*'([^']*)'\)""", page):
    keys.update(m.groups())
# layer labels: the text after a label's swatch markup; category names
body_layers = re.search(r'function layers\(\)\{(.*?)\n\}', page, re.S).group(1)
for lit in re.findall(r"'([^']*)'", body_layers):
    t = lit.rsplit('>', 1)[-1].strip()
    if (' ' in t or re.match(r'^[A-Z◆●▮]', t)) and not t.startswith('<'):
        keys.add(t)
for m in re.finditer(r"""\{wars:'([^']+)', sanctions:'([^']+)', kosovo:'([^']+)'\}""", page):
    keys.update(m.groups())
for m in re.finditer(r"""\{smuggling:'([^']+)', trafficking:'([^']+)', both:'([^']+)'\}""", page):
    keys.update(m.groups())
lanes = re.search(r'var LANES = \[(.*?)\];', page, re.S).group(1)
keys.update(re.findall(r"(?:title|sub):'([^']+)'", lanes))
keys.update(re.findall(r"""(\w+|'[^']+'):'#[0-9a-f]{6}'""", re.search(r'var ACTOR = \{(.*?)\};', page).group(1)))
keys = {k.strip("'") for k in keys}
regions = {r['region'].strip() for r in csv.DictReader(open(ROOT / 'data' / 'ocindex.csv', encoding='utf-8'))}
keys |= regions
keys |= {r['note'] for r in csv.DictReader(open(ROOT / 'data' / 'tip.csv', encoding='utf-8')) if r['note']}
keys |= {r['note'] for r in csv.DictReader(open(ROOT / 'data' / 'icmpd.csv', encoding='utf-8')) if r['note']}


class Fixed(html.parser.HTMLParser):
    # The body's fixed text, as translatePage() looks it up.
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.dl = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('script', 'style'):
            self.skip += 1
        for k in ('title', 'aria-label', 'alt', 'placeholder'):
            if a.get(k):
                keys.add(a[k])
    def handle_endtag(self, tag):
        if tag in ('script', 'style'):
            self.skip -= 1
    def handle_data(self, d):
        if not self.skip and d.strip():
            keys.add(d.strip())


body = page[page.index('<body>'):page.index('<script src="tour-steps.js')]
for m in re.finditer(r'<(\w+)[^>]*\bdata-l\b[^>]*>(.*?)</\1>', body, re.S):
    keys.add(m.group(2).strip())
body_wo = re.sub(r'<(\w+)[^>]*\bdata-l\b[^>]*>.*?</\1>', '', body, flags=re.S)
Fixed().feed(body_wo)
keys = {k for k in keys if re.search(r'[A-Za-z]{2}', k) and k not in ('English', 'Srpski')}
out = subprocess.run(['node', '-e', "global.window={};require('./i18n-sr.js');process.stdout.write(JSON.stringify(window.SR))"],
                     cwd=ROOT, capture_output=True, text=True, check=True).stdout
sr = json.loads(out)
# A translation that contains its own key but differs from it would grow on every lookup of the page's text.
bad = sorted(k for k in sr if sr[k] != k and len(k) > 3 and k in sr[k])
missing = sorted(k for k in keys if k not in sr)
if '--all' in sys.argv:
    print('\n'.join(sorted(keys)))
elif missing or bad:
    print('\n'.join(['MISSING ' + k for k in missing] + ['SAME ' + k for k in bad]))
    sys.exit(1)
else:
    print(f'{len(keys)} strings, all translated')

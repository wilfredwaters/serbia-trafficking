"""The build refuses bad rows: an event with no link, an event with no Serbian, a line with no voice.

  python3 tests/test_build.py
"""
import shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(edit):
    # Copy the repo's tools, data, audio and page, break one file, build.
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for d in ('tools', 'data', 'audio'):
            shutil.copytree(ROOT / d, t / d)
        for f in ROOT.glob('*.js'):
            shutil.copy(f, t)
        shutil.copy(ROOT / 'index.html', t)
        edit(t / 'data')
        return subprocess.run([sys.executable, str(t / 'tools' / 'build.py')], capture_output=True, text=True)


def add_line(name, line):
    def edit(d):
        with open(d / name, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    return edit


ok = run(lambda d: None)
assert ok.returncode == 0, ok.stderr
assert '24 narrated lines' in ok.stdout, ok.stdout

nolink = run(add_line('events.csv', 'zz,2026-01-01,,2026,context,Region,both,T,Short.,Text.,a source without a link,search'))
assert nolink.returncode != 0 and 'without a link' in nolink.stderr, nolink.stderr

nosr = run(add_line('events.csv', 'zz,2026-01-01,,2026,context,Region,both,T,Short.,Text.,X|https://example.org,search'))
assert nosr.returncode != 0 and 'no Serbian for event zz' in nosr.stderr, nosr.stderr

novoice = run(add_line('narration.csv', 'zz,2026,"A line.","Red."'))
assert novoice.returncode != 0 and 'not voiced' in novoice.stderr, novoice.stderr

noarrow = run(add_line('flows.csv', '2010,through,sex,Romania,named,'))
assert noarrow.returncode != 0 and 'origins>onward' in noarrow.stderr, noarrow.stderr

nosrc = run(add_line('flows.csv', '2000,through,sex,Romania>Italy,study,'))
assert nosrc.returncode != 0 and 'needs a source' in nosrc.stderr, nosrc.stderr

short = run(add_line('icmpd.csv', '2000,Germany,9999,y2003'))
assert short.returncode != 0 and 'Total' in short.stderr, short.stderr

print('build tests pass')

"""Turn the two downloaded spreadsheets in raw/ into the CSVs in data/.

    raw/global_oc_index.xlsx  ->  data/ocindex.csv     every country, 2021, 2023, 2025:
                                                       human trafficking and human smuggling scores
    raw/frontex_ibc.xlsx      ->  data/frontex_wb.csv  Western Balkan route detections, per year
                                                       and nationality

Run with an interpreter that has openpyxl (python3.13 here):  python3.13 tools/import_raw.py
raw/ is git-ignored; PROVENANCE.md records each file's SHA-256 and where it came from.
"""
import csv
import pathlib
import re
from collections import defaultdict

import openpyxl

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, DATA = ROOT / 'raw', ROOT / 'data'

OC_YEARS = (2021, 2023, 2025)
OC_COLS = ('Human trafficking', 'Human smuggling')
FX_ROUTE = 'Western Balkan Route'
FX_HEADER_ROW = 4                     # the month names sit on the fifth row of the sheet
MONTH = re.compile(r'^[A-Z]{3}(\d{4})$')


def ocindex():
    # One row per country and edition; the sheet's own column names locate the two scores.
    wb = openpyxl.load_workbook(RAW / 'global_oc_index.xlsx', read_only=True)
    out = []
    for year in OC_YEARS:
        rows = list(wb[f'{year}_dataset'].iter_rows(values_only=True))
        head = rows[0]
        ht, hs = (head.index(c) for c in OC_COLS)
        for r in rows[1:]:
            if not r[2]:
                continue
            out.append([r[2], r[0], r[1], year, r[ht], r[hs]])
    with open(DATA / 'ocindex.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['country', 'continent', 'region', 'year', 'trafficking', 'smuggling'])
        w.writerows(sorted(out, key=lambda r: (r[0], r[3])))
    print(f'ocindex.csv: {len(out)} rows')


def frontex():
    # Monthly apprehensions on the Western Balkan route, summed per calendar year and nationality.
    wb = openpyxl.load_workbook(RAW / 'frontex_ibc.xlsx', read_only=True)
    rows = list(wb['Detections_of_IBC'].iter_rows(values_only=True))
    head = rows[FX_HEADER_ROW]
    years = [(i, int(MONTH.match(h).group(1))) for i, h in enumerate(head) if h and MONTH.match(str(h))]
    last = [h for h in head if h and MONTH.match(str(h))][-1]
    tot = defaultdict(int)
    for r in rows[FX_HEADER_ROW + 1:]:
        if r[0] != FX_ROUTE:
            continue
        for i, y in years:
            if isinstance(r[i], (int, float)):
                tot[(y, r[2])] += int(r[i])
    with open(DATA / 'frontex_wb.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['year', 'nationality', 'detections'])
        for (y, n), v in sorted(tot.items(), key=lambda kv: (kv[0][0], -kv[1])):
            if v:
                w.writerow([y, n, v])
    print(f'frontex_wb.csv: {len(tot)} year-nationality pairs; data runs to {last}')


ocindex()
frontex()

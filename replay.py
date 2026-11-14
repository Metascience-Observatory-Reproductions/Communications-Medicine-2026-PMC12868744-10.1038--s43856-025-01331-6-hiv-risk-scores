"""Regenerate Supplementary Data 1 (Sheet1) of the Communications Medicine paper with NumPy.

One seeded program: np.random.seed(42), one 32-bit word consumed (randint), ten normal draws
that do not appear in the sheet, then four columns of 16 normal draws, one column after the other
(Framingham, DAD, Random_Forest, PaPaGei).  Mean and SD depend on the CVD_Status label of the row.
Writes compare.csv (published, generated, diff) and exits non-zero on any mismatch.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CSV = next(HERE.glob('*-hiv-risk-scores.csv'))

# column: (mean, sd) for 'No CVD' rows, (mean, sd) for 'CVD' rows
PARAMS = {
    'Framingham':    ((0.45, 0.06), (0.60, 0.05)),
    'DAD':           ((0.42, 0.09), (0.52, 0.08)),
    'Random_Forest': ((0.35, 0.12), (0.82, 0.10)),
    'PaPaGei':       ((0.33, 0.08), (0.95, 0.05)),
}

rows = list(csv.DictReader(open(CSV, encoding='utf-8')))
n = len(rows)
cvd = np.array([r['CVD_Status'] == 'CVD' for r in rows])

np.random.seed(42)
np.random.randint(0, 2**16)       # one 32-bit word consumed first (see README, Technical notes)
np.random.normal(size=10)         # ten draws that do not appear in the sheet
gen = {}
for col, (neg, pos) in PARAMS.items():
    loc = np.where(cvd, pos[0], neg[0])
    scale = np.where(cvd, pos[1], neg[1])
    gen[col] = np.random.normal(loc, scale)     # one draw per patient, in row order

out, ok, total, bad = [], 0, 0, []
for i, r in enumerate(rows):
    rec = {'Patient_ID': r['Patient_ID'], 'CVD_Status': r['CVD_Status']}
    for col in PARAMS:
        pub = float(r[col])
        g = float(gen[col][i])
        d = pub - g
        rec[f'{col}_published'] = r[col]
        rec[f'{col}_generated'] = repr(g)
        rec[f'{col}_diff'] = '0' if d == 0 else f'{d:.2e}'
        total += 1
        if abs(d) <= 5e-7 + 1e-12:         # published to 6 decimals = round(generated, 6)
            ok += 1
        else:
            bad.append((r['Patient_ID'], col, pub, g))
    out.append(rec)

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for col in PARAMS:
    k = sum(abs(float(r[col]) - gen[col][i]) <= 5e-7 + 1e-12 for i, r in enumerate(rows))
    print(f'{col}: {k} of {n} cells reproduced')
for b in bad:
    print('MISMATCH', b)
print(f'\n{ok} of {total} cells reproduced at the printed precision (6 decimals).')
sys.exit(0 if ok == total else 1)

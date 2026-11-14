"""Consistency checks on Supplementary Data 1 that need no generator knowledge, plus two that use the
NumPy stream.  Prints numbered observations; the README quotes these numbers."""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(next(HERE.glob('*-hiv-risk-scores.csv')), encoding='utf-8')))
COLS = ['Framingham', 'DAD', 'Random_Forest', 'PaPaGei']
cvd = np.array([r['CVD_Status'] == 'CVD' for r in rows])
X = {c: np.array([float(r[c]) for r in rows]) for c in COLS}
n = len(rows)


def auroc(score, y):
    order = score.argsort(kind='mergesort')
    ranks = np.empty(len(score))
    # average ranks for ties
    s = score[order]
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and s[j + 1] == s[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return (ranks[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (~y).sum())


print('1. Size of the sheet')
print(f'   {n} patients: {cvd.sum()} "CVD", {(~cvd).sum()} "No CVD"; CVD rows are Patient_ID '
      f'{[r["Patient_ID"] for r in rows if r["CVD_Status"] == "CVD"]}')
print('   The paper: 80 participants, 13 (16%) with cardiologist-confirmed CVD; 3/16 = '
      f'{3 / 16:.1%}')

print('2. AUROC computed from the sheet (CVD = positive) vs the paper\'s Table 2 (mean over 10 bootstrap resamples)')
paper = {'Framingham': 0.551, 'DAD': 0.462, 'Random_Forest': 0.744, 'PaPaGei': 0.769}
for c in COLS:
    print(f'   {c:14s} sheet {auroc(X[c], cvd):.3f}   Table 2 {paper[c]:.3f}')

print('3. Separation of the labels in the sheet (min of CVD rows vs max of No CVD rows)')
for c in COLS:
    lo, hi = X[c][cvd].min(), X[c][~cvd].max()
    print(f'   {c:14s} CVD min {lo:.6f}  No CVD max {hi:.6f}  -> {"fully separated" if lo > hi else "overlap"}')

print('4. Per-label mean and SD (n = 3 CVD, 13 No CVD)')
for c in COLS:
    print(f'   {c:14s} No CVD {X[c][~cvd].mean():.3f} +- {X[c][~cvd].std(ddof=1):.3f}   '
          f'CVD {X[c][cvd].mean():.3f} +- {X[c][cvd].std(ddof=1):.3f}')

print('5. Rounding and range')
dec = max(len(r[c].split('.')[1]) for r in rows for c in COLS)
print(f'   at most {dec} decimals in every cell; all values in [{min(X[c].min() for c in COLS):.3f}, '
      f'{max(X[c].max() for c in COLS):.3f}]; cells with fewer than 6 printed decimals: '
      f'{sum(len(r[c].split(".")[1]) < 6 for r in rows for c in COLS)} (trailing zero dropped)')

print('6. Are the CVD-row parameters special?  Fit value = a + b*draw to the 3 CVD cells of each column,')
print('   using the draws at the replay positions, then the same fit with the draw positions shifted.')
np.random.seed(42)
np.random.randint(0, 2**16)
z = np.random.standard_normal(10 + 4 * n + 400)
idx = np.flatnonzero(cvd)
for k, c in enumerate(COLS):
    base = 10 + n * k
    res = []
    for shift in range(400):
        zz = z[base + shift + idx]
        A = np.c_[np.ones(3), zz]
        co = np.linalg.lstsq(A, X[c][idx], rcond=None)[0]
        r = np.abs(A @ co - X[c][idx]).max()
        res.append((shift, co, r))
    s0 = res[0]
    # fits that are as exact as the printed digits AND have parameters with at most 2 decimals
    hits = [s for s in res if s[2] < 1e-6 and np.allclose(np.round(s[1], 2), s[1], atol=2e-4)]
    print(f'   {c:14s} replay position: a={s0[1][0]:.4f} b={s0[1][1]:.4f} max resid {s0[2]:.1e}; '
          f'offsets (of 400 tried) with such an exact fit and 2-decimal a, b: {[h[0] for h in hits]}')

print('7. The three CVD cells of each column in units of the No CVD parameters, (published - mean)/sd:')
neg = {'Framingham': (0.45, 0.06), 'DAD': (0.42, 0.09), 'Random_Forest': (0.35, 0.12), 'PaPaGei': (0.33, 0.08)}
for c in COLS:
    m, s = neg[c]
    print(f'   {c:14s}', np.round((X[c][idx] - m) / s, 2).tolist())

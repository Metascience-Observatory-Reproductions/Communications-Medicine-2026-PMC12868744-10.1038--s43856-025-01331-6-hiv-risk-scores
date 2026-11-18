# Reproducing data in "Foundation models enable wearable signal screening for cardiovascular disease among people living with HIV" with a random number generator

**Summary**

- All 64 numeric cells of Supplementary Data 1 (`Sheet1`: 16 patients × the columns `Framingham`, `DAD`, `Random_Forest`, `PaPaGei`) equal the output of one seeded NumPy program, `np.random.seed(42)` followed by 64 consecutive `np.random.normal` draws, to the six printed decimals.
- The mean and standard deviation depend on the row's `CVD_Status` label; the draws themselves are shared by the "CVD" and "No CVD" rows.
- The paper presents these columns as per-patient predicted likelihoods of a model comparison for its real clinical cohort (Fig. 2); the data availability statement points to this file as source data. The paper does not say the values were generated.
- The sheet holds 16 patients (3 "CVD"), the paper's cohort is 80 (13 CVD), and the sheet's AUROCs (1.000, 0.718, 1.000, 1.000) differ from Table 2 (0.551, 0.462, 0.744, 0.769).

## Paper

Mesinovic M, Bich HH, Trieu LV, Quoc VN, Thanh NN, Hoang TAN, Hoang MTV, Khanh PNQ, Vo XH, Hong PV, Van KLD, Minh YL, Thwaites L, Zhu T. "Foundation models enable wearable signal screening for cardiovascular disease among people living with HIV". *Communications Medicine* 6, article 72 (2026). DOI: [10.1038/s43856-025-01331-6](https://doi.org/10.1038/s43856-025-01331-6). Europe PMC: [PMC12868744](https://europepmc.org/article/PMC/PMC12868744).

## Dataset

Supplementary Data 1 (`43856_2025_1331_MOESM1_ESM.xlsx`, open access in the PMC bucket) has one sheet with the columns `Patient_ID`, `CVD_Status`, `Framingham`, `DAD`, `Random_Forest`, `PaPaGei` and 16 patient rows. `Communications-Medicine-2026-PMC12868744-10.1038--s43856-025-01331-6-hiv-risk-scores.csv` is a transcription (values read with openpyxl, nothing rounded).

What the paper says:

- Methods, Data acquisition and processing: "Cardiovascular risk was assessed using the Framingham Risk Score for general cardiovascular disease26 and its D:A:D-modified version, each calculated using baseline clinical and laboratory inputs."
- Results, Dataset: "Each participant was assessed for cardiovascular risk using Framingham and D:A:D-modified Framingham scores"; the cohort is 80 people living with HIV, 13 of whom had cardiologist-confirmed CVD.
- Fig. 2 caption: "Predicted CVD likelihood distributions across models stratified by CVD label." and "We visualised predicted CVD probabilities for each model using violin plots split by ground-truth status".
- Data availability: "The source data for Figs. 2, 3, and 4 may be found in the appropriately labelled Supplementary Data files."

The article's sentences about randomness concern random forests and bootstrap resampling; none mentions simulated or generated values.

## Finding

A recipe that reproduces every cell (Python, as the authors' pipeline is Python):

```python
import numpy as np
np.random.seed(42)
np.random.randint(0, 2**16)        # one 32-bit word consumed first
np.random.normal(size=10)          # 10 draws that do not appear in the sheet
cvd = (CVD_Status == "CVD")        # the 16 labels, taken from the sheet
params = {                         # (No CVD mean, sd), (CVD mean, sd)
    "Framingham":    ((0.45, 0.06), (0.60, 0.05)),
    "DAD":           ((0.42, 0.09), (0.52, 0.08)),
    "Random_Forest": ((0.35, 0.12), (0.82, 0.10)),
    "PaPaGei":       ((0.33, 0.08), (0.95, 0.05)),
}
for col, (neg, pos) in params.items():   # columns drawn one after the other
    loc, scale = np.where(cvd, pos[0], neg[0]), np.where(cvd, pos[1], neg[1])
    sheet[col] = np.random.normal(loc, scale)   # one draw per patient, in row order
```

- **Distributions.** Normal draws. "No CVD" rows: Framingham N(0.45, 0.06), DAD N(0.42, 0.09), Random_Forest N(0.35, 0.12), PaPaGei N(0.33, 0.08). "CVD" rows: N(0.60, 0.05), N(0.52, 0.08), N(0.82, 0.10), N(0.95, 0.05).
- **Stream positions.** The 64 cells are 64 consecutive draws (positions 10–73): Patient 1 to 16 of Framingham, then DAD, Random_Forest, PaPaGei. Positions 0–9 are not in the sheet.
- **How the parameters were found.** The "No CVD" parameters come from the detector's seeded search: its screen of the workbook reported the Framingham column, and a screen of each other column (`screen/moesm1_columns/`) found the same seed, generator and stream. The "CVD" parameters were then fitted from the three CVD cells of each column at the same draw positions. They come out as round numbers (check 6 below), and no other draw position of the 400 tried gives such a fit.
- **Derived columns.** None; every column is drawn directly.
- The paper does not say these values were simulated, generated or randomly initialised.

How to run: `python replay.py` regenerates all cells with NumPy and writes `compare.csv`. It prints:

```
Framingham: 16 of 16 cells reproduced
DAD: 16 of 16 cells reproduced
Random_Forest: 16 of 16 cells reproduced
PaPaGei: 16 of 16 cells reproduced

64 of 64 cells reproduced at the printed precision (6 decimals).
```

## Published vs generated values

Built from `compare.csv` (generated values rounded to the printed six decimals; exact outputs and differences are in the file; the largest absolute difference is below 5e-7 in every cell). "CVD" rows are patients 1, 2 and 9.

<table>
<tr><th rowspan="2">Patient_ID</th><th rowspan="2">CVD_Status</th><th colspan="2">Framingham</th><th colspan="2">DAD</th><th colspan="2">Random_Forest</th><th colspan="2">PaPaGei</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>CVD</td><td>0.603992</td><td>0.603992</td><td>0.582335</td><td>0.582335</td><td>0.729281</td><td>0.729281</td><td>0.996529</td><td>0.996529</td></tr>
<tr><td>2</td><td>CVD</td><td>0.592024</td><td>0.592024</td><td>0.431912</td><td>0.431912</td><td>0.938863</td><td>0.938863</td><td>0.983888</td><td>0.983888</td></tr>
<tr><td>3</td><td>No CVD</td><td>0.451333</td><td>0.451333</td><td>0.521721</td><td>0.521721</td><td>0.444264</td><td>0.444264</td><td>0.385875</td><td>0.385875</td></tr>
<tr><td>4</td><td>No CVD</td><td>0.424332</td><td>0.424332</td><td>0.453581</td><td>0.453581</td><td>0.668721</td><td>0.668721</td><td>0.343888</td><td>0.343888</td></tr>
<tr><td>5</td><td>No CVD</td><td>0.418091</td><td>0.418091</td><td>0.385217</td><td>0.385217</td><td>0.381618</td><td>0.381618</td><td>0.382983</td><td>0.382983</td></tr>
<tr><td>6</td><td>No CVD</td><td>0.442951</td><td>0.442951</td><td>0.315711</td><td>0.315711</td><td>0.547013</td><td>0.547013</td><td>0.34929</td><td>0.349290</td></tr>
<tr><td>7</td><td>No CVD</td><td>0.463325</td><td>0.463325</td><td>0.47095</td><td>0.470950</td><td>0.405298</td><td>0.405298</td><td>0.316544</td><td>0.316544</td></tr>
<tr><td>8</td><td>No CVD</td><td>0.403921</td><td>0.403921</td><td>0.356599</td><td>0.356599</td><td>0.360311</td><td>0.360311</td><td>0.423181</td><td>0.423181</td></tr>
<tr><td>9</td><td>CVD</td><td>0.607123</td><td>0.607123</td><td>0.409765</td><td>0.409765</td><td>0.669004</td><td>0.669004</td><td>0.937713</td><td>0.937713</td></tr>
<tr><td>10</td><td>No CVD</td><td>0.447921</td><td>0.447921</td><td>0.38822</td><td>0.388220</td><td>0.43658</td><td>0.436580</td><td>0.268427</td><td>0.268427</td></tr>
<tr><td>11</td><td>No CVD</td><td>0.51806</td><td>0.518060</td><td>0.378468</td><td>0.378468</td><td>0.24879</td><td>0.248790</td><td>0.426974</td><td>0.426974</td></tr>
<tr><td>12</td><td>No CVD</td><td>0.443715</td><td>0.443715</td><td>0.425999</td><td>0.425999</td><td>0.288401</td><td>0.288401</td><td>0.42868</td><td>0.428680</td></tr>
<tr><td>13</td><td>No CVD</td><td>0.418493</td><td>0.418493</td><td>0.404134</td><td>0.404134</td><td>0.344776</td><td>0.344776</td><td>0.204068</td><td>0.204068</td></tr>
<tr><td>14</td><td>No CVD</td><td>0.564766</td><td>0.564766</td><td>0.52808</td><td>0.528080</td><td>0.316964</td><td>0.316964</td><td>0.381036</td><td>0.381036</td></tr>
<tr><td>15</td><td>No CVD</td><td>0.328397</td><td>0.328397</td><td>0.482856</td><td>0.482856</td><td>0.162432</td><td>0.162432</td><td>0.166446</td><td>0.166446</td></tr>
<tr><td>16</td><td>No CVD</td><td>0.517165</td><td>0.517165</td><td>0.404553</td><td>0.404553</td><td>0.254524</td><td>0.254524</td><td>0.415558</td><td>0.415558</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Size.** The sheet has 16 patients (3 "CVD", 13 "No CVD"); the paper's cohort is 80 with 13 CVD cases (16%); 3/16 is 18.8%.
2. **AUROC against Table 2.** Computed from the sheet with CVD as the positive class: Framingham 1.000, DAD 0.718, Random_Forest 1.000, PaPaGei 1.000. Table 2 reports 0.551, 0.462, 0.744 and 0.769 (means over 10 bootstrap resamples), so the sheet's values are not the values behind Table 2, and not obviously those of Fig. 2 either (see Open checks).
3. **Separation.** Framingham, Random_Forest and PaPaGei separate the two labels completely in the sheet (lowest CVD value above highest No CVD value: 0.592 vs 0.565; 0.669004 vs 0.668721; 0.938 vs 0.429). DAD overlaps. The Results text says "Framingham and D:A:D showed narrow, overlapping distributions".
4. **Per-label means.** Framingham 0.449 (No CVD) and 0.601 (CVD); DAD 0.424 and 0.475; Random_Forest 0.374 and 0.779; PaPaGei 0.346 and 0.973.
5. **Rounding.** At most six decimals in every cell, all values between 0.162 and 0.997; eight cells show fewer than six decimals because a trailing zero was dropped.
6. **Round parameters at the replay position.** Fitting value = a + b × draw to the three CVD cells of a column gives (a, b) = (0.6000, 0.0500), (0.5200, 0.0800), (0.8200, 0.1000), (0.9500, 0.0500) with residuals below 4e-7. Among 400 draw offsets tried per column, only offset 0 (the replay position) gives an equally exact fit with two-decimal parameters.
7. **CVD cells in units of the No CVD parameters.** Framingham [2.57, 2.37, 2.62], DAD [1.8, 0.13, -0.11], Random_Forest [3.16, 4.91, 2.66], PaPaGei [8.33, 8.17, 7.6] standard deviations from the No CVD mean.

## Not explained

- **Stream positions 0–9** (ten normal draws before the first column) do not appear in this sheet. They might have produced values elsewhere, or the program might have had an earlier step; the rest of the sheet does not say.
- **The label vector.** Which patients are "CVD" (1, 2, 9) is not reproduced; the labels were read from the sheet and not tested against any generator.
- **Supplementary Data 2–5** (embeddings plotted in Figs. 3–4) were screened with `rngdetect` (`screen/moesm2` … `moesm5`) and produced no match.
- **Why the sheet has 16 patients**, how its columns relate to the paper's 80 patients and Table 2, and whether the "CVD" means 0.60, 0.52, 0.82, 0.95 were chosen on purpose are not explained by the paper.

## Open checks

- Whether Fig. 2 was drawn from this sheet. By eye, a split violin plot of the 16 rows has similar shapes (Framingham CVD narrow near 0.6, PaPaGei CVD near 0.95), but the published violins extend further (to about -0.05 for PaPaGei No CVD and about 1.2 for Random_Forest CVD); the figure was not digitised.
- Whether the first author's other work (dissertation, preprint) contains an earlier version of this table; not searched.
- The paper's Code availability statement cites reference 38; its contents were not examined.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Technical notes

- The generator is `numpy_legacy:normal:even:w1`: `numpy.random.RandomState(42)`, one 32-bit word consumed (e.g. by `randint(0, 2**16)`), then legacy polar-method normal draws with an empty cached pair ("even" alignment). `normal(loc, scale)` equals `loc + scale * standard_normal()` draw by draw, which is why the replay can vary loc and scale per row.
- Ten normal draws (five polar pairs) precede the first column, so the 64 cells occupy normal-stream positions 10–73.

## Related reproductions

No author overlap was found with the existing reproduction repositories or the other flagged papers in this screen (compared by given-name initial and family name using `metadata.json`; GitHub itself was not queried).

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 43856_2025_1331_MOESM1_ESM.xlsx [Sheet1], column 'Framingham' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(0.45, 0.06, 26)` | — | 12–25 | 13 of 13 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `Communications-Medicine-2026-PMC12868744-10.1038--s43856-025-01331-6-hiv-risk-scores.csv` | Supplementary Data 1, Sheet1, transcribed |
| `replay.py` | NumPy replay of all 64 cells; writes `compare.csv`; exits non-zero on a mismatch |
| `checks.py` | consistency checks (AUROC vs Table 2, separation, round-parameter test) |
| `compare.csv` | published, generated and difference for every cell |
| `screen/` | saved `rngdetect screen` output for the three other columns of Sheet1 and for Supplementary Data 2–5 |
| `requirements.txt` | `numpy` |
| `sources/` | downloaded supplementary files and figures (not committed) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "M.M. is supported by the Rhodes Trust and the EPSRC CDT Health Data Science. T.Z. is supported by the Royal Academy of Engineering. L.T. is funded by the Wellcome Trust."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

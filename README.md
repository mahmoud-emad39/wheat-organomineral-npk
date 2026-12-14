# Wheat: organomineral vs mineral phosphorus fertiliser

A small Python analysis comparing an organomineral phosphorus fertiliser (OMF) with a
conventional mineral phosphorus fertiliser (MF) applied at the same P rates to wheat in
a pot experiment.

## The question

At equal amounts of applied phosphorus, does the organomineral fertiliser give wheat the
same nitrogen and potassium nutrition as the mineral fertiliser?

## Data

`data/wheat_npk.csv` is a tidy table of the treatment means and standard errors printed in
Tables 2, 3 and 4 of Erenoğlu et al. (2023).

The experiment applied three P rates
(25, 50 and 75 mg P per kg soil) of each fertiliser, plus an untreated control, and measured
N and K concentration and uptake in the shoot at tillering (45 days) and in the stover and
grain at maturity (150 days).

**Reference:** Erenoğlu, E. B., Morsy Mohammed Morsy, M. E., and Dündar, Ş. (2023). The effect of organomineral fertilizer phosphorus on the availability of phosphorus in a calcareous soil. *Applied Ecology and Environmental Research*, 21(5), 4545-4562. https://doi.org/10.15666/aeer/2105_45454562

Columns: `table`, `sampling`, `variable`, `organ`, `unit`, `treatment`, `form`,
`rate_mg_kg`, `mean`, `se`, `duncan`.

## What the script does

`analysis.py` (pandas + matplotlib):

1. Reads `data/wheat_npk.csv` and keeps the tillering shoot rows (Table 2).
2. Prints, for each P rate, OMF minus MF for shoot N and K concentration and for N and K
   uptake, both as an absolute difference and as a percentage of the MF value.
3. Draws a two-panel figure of shoot N concentration and N uptake against P applied, with
   standard error bars, and saves it to `figures/wheat_npk.png`.

## How to run it

```bash
pip install pandas matplotlib
python3 analysis.py
```

Run it from the repository root so the relative paths to `data/` and `figures/` resolve.

## What the result shows

Printed output and figure:

| variable | rate (mg P/kg) | OMF | MF | OMF − MF | % |
|---|---|---|---|---|---|
| N_conc (%) | 25 | 3.51 | 3.83 | −0.32 | −8.4 |
| N_conc (%) | 50 | 3.84 | 4.07 | −0.23 | −5.7 |
| N_conc (%) | 75 | 3.86 | 4.27 | −0.41 | −9.6 |
| K_conc (%) | 25 | 7.38 | 7.28 | +0.10 | +1.4 |
| K_conc (%) | 50 | 6.81 | 7.11 | −0.30 | −4.2 |
| K_conc (%) | 75 | 6.95 | 6.82 | +0.13 | +1.9 |
| N_uptake (mg/pot) | 25 | 97 | 94 | +3 | +3.2 |
| N_uptake (mg/pot) | 50 | 117 | 115 | +2 | +1.7 |
| N_uptake (mg/pot) | 75 | 117 | 125 | −8 | −6.4 |
| K_uptake (mg/pot) | 25 | 203 | 180 | +23 | +12.8 |
| K_uptake (mg/pot) | 50 | 207 | 200 | +7 | +3.5 |
| K_uptake (mg/pot) | 75 | 210 | 202 | +8 | +4.0 |

- Both fertilisers raised shoot N well above the untreated control (2.88 % N, 48 mg N per pot).
- Shoot N concentration was lower under OMF than under MF at all three rates, by 0.23 to
  0.41 percentage points (6 to 10 %).
- N uptake was close at 25 and 50 mg P per kg, and lower under OMF at 75.
- K uptake in the shoot was higher under OMF at all three rates, by 4 to 13 %.

![Nitrogen in the wheat shoot at tillering, OMF vs MF](figures/wheat_npk.png)

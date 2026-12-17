# Wheat: organomineral vs mineral phosphorus fertiliser

A small Python analysis of the treatment means printed in the paper, and an R analysis of
the plot-level data, comparing an organomineral phosphorus fertiliser (OMF) with a
conventional mineral phosphorus fertiliser (MF) applied at the same P rates to wheat in
a pot experiment.

## The question

At equal amounts of applied phosphorus, does the organomineral fertiliser give wheat the
same nitrogen and potassium nutrition as the mineral fertiliser, and does that hold from
tillering through to maturity?

## Data

`data/wheat_npk.csv` is a tidy table of the treatment means, standard errors and Duncan
grouping letters printed in Tables 2, 3 and 4 of Erenoğlu et al. (2023).

The experiment applied three P rates
(25, 50 and 75 mg P per kg soil) of each fertiliser, plus an untreated control, and measured
N and K concentration and uptake in the shoot at tillering (45 days) and in the stover and
grain at maturity (150 days).

**Reference:** Erenoğlu, E. B., Morsy Mohammed Morsy, M. E., and Dündar, Ş. (2023). The effect of organomineral fertilizer phosphorus on the availability of phosphorus in a calcareous soil. *Applied Ecology and Environmental Research*, 21(5), 4545-4562. https://doi.org/10.15666/aeer/2105_45454562

Columns: `table`, `sampling`, `variable`, `organ`, `unit`, `treatment`, `form`,
`rate_mg_kg`, `mean`, `se`, `duncan`.

Every number taken from the paper is one of those printed values, used unchanged. The data
file holds treatment means and standard errors, not plot-level measurements, so no test is
recomputed from it: where a difference is called separated, that comes from the paper's
own Duncan letters (two treatments sharing no letter are separated by the test the paper
reports). The source tables give no replicate count, so none is stated.

`data/trial_tidy.csv` is a second file and holds the plot-level values, one row per
measured value, with the replicate numbers. `analysis.R` fits the ANOVA and the Tukey
tests on that file, as described under "The R analysis" below.

## What the scripts do

Three Python scripts, each runnable on its own, plus `run_all.py` to run all of them in
order.

**`analysis.py`** (pandas + matplotlib), the tillering stage, Table 2:

1. Reads `data/wheat_npk.csv` and keeps the tillering shoot rows.
2. Prints, for each P rate, OMF minus MF for shoot N and K concentration and for N and K
   uptake, both as an absolute difference and as a percentage of the MF value.
3. Draws a two-panel figure of shoot N concentration and N uptake against P applied, with
   standard error bars, and saves it to `figures/wheat_npk.png`.

**`maturity.py`** (pandas + matplotlib), the maturity stage, Tables 3 and 4:

1. Keeps the maturity rows and prints the same OMF minus MF comparison for all six things
   measured at maturity: N and K in the stover, N and K in the grain, and total N and K
   uptake in stover plus grain.
2. Prints the two Duncan letters of each pair, so it is visible whether the paper's test
   separated that pair.
3. Counts how many of the 18 OMF-MF pairs at maturity are separated, and shows how the
   untreated control sits against the fertilised treatments.
4. Draws a four-panel figure of total N uptake, total K uptake, grain N and grain K against
   P applied, and saves it to `figures/wheat_maturity.png`.

**`statistics.py`** (pandas), the full statistics tables:

1. `results/treatment_means.csv` - all 70 treatment means exactly as printed, with their
   standard errors and Duncan letters, across all three tables.
2. `results/pairwise_treatments.csv` - all 210 pairs of treatments within a measurement,
   each with the difference, that difference as a percentage of the second treatment, both
   Duncan letters, and whether the letters separate the pair.
3. `results/omf_vs_mf.csv` - the 30 OMF-MF comparisons at equal P rate (12 at tillering,
   18 at maturity), with means, standard errors, letters, difference, percentage and
   whether the letters separate the pair.

## How to run it

```bash
pip install -r requirements.txt
python3 run_all.py
```

`run_all.py` runs all three scripts from the repository root, so the relative paths to
`data/`, `figures/` and `results/` resolve. Each script can also be run on its own
(`python3 maturity.py`) from the repository root. Requires pandas and matplotlib.

## What the result shows

### Tillering (45 days), Table 2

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
  0.41 percentage points (6 to 10 %). The paper's Duncan letters do not separate OMF from
  MF at any rate, so these are differences between means, not significant differences.
- N uptake was close at 25 and 50 mg P per kg, and lower under OMF at 75.
- K uptake in the shoot was higher under OMF at all three rates, by 4 to 13 %, and at
  25 mg P per kg that is the one tillering pair the Duncan letters do separate (203 against
  180 mg per pot).

![Nitrogen in the wheat shoot at tillering, OMF vs MF](figures/wheat_npk.png)

### Maturity (150 days), Tables 3 and 4

| variable | organ | rate | OMF | MF | OMF − MF | % | Duncan |
|---|---|---|---|---|---|---|---|
| N_conc (%) | stover | 25 | 0.55 | 0.55 | 0.00 | 0.0 | a / a |
| N_conc (%) | stover | 50 | 0.48 | 0.53 | −0.05 | −9.4 | abc / ab |
| N_conc (%) | stover | 75 | 0.44 | 0.49 | −0.05 | −10.2 | c / abc |
| K_conc (%) | stover | 25 | 3.09 | 3.28 | −0.19 | −5.8 | a / a |
| K_conc (%) | stover | 50 | 2.87 | 3.24 | −0.37 | −11.4 | a / a |
| K_conc (%) | stover | 75 | 2.90 | 2.96 | −0.06 | −2.0 | a / a |
| N_conc (%) | grain | 25 | 2.59 | 2.33 | +0.26 | +11.2 | a / ab |
| N_conc (%) | grain | 50 | 2.38 | 2.33 | +0.05 | +2.1 | ab / ab |
| N_conc (%) | grain | 75 | 2.29 | 2.22 | +0.07 | +3.2 | ab / b |
| K_conc (%) | grain | 25 | 0.45 | 0.52 | −0.07 | −13.5 | b / a |
| K_conc (%) | grain | 50 | 0.51 | 0.54 | −0.03 | −5.6 | ab / a |
| K_conc (%) | grain | 75 | 0.49 | 0.54 | −0.05 | −9.3 | ab / a |
| N_uptake_total (mg/pot) | stover+grain | 25 | 418 | 381 | +37 | +9.7 | ab / b |
| N_uptake_total (mg/pot) | stover+grain | 50 | 386 | 385 | +1 | +0.3 | b / b |
| N_uptake_total (mg/pot) | stover+grain | 75 | 418 | 432 | −14 | −3.2 | ab / a |
| K_uptake_total (mg/pot) | stover+grain | 25 | 924 | 1004 | −80 | −8.0 | a / a |
| K_uptake_total (mg/pot) | stover+grain | 50 | 919 | 991 | −72 | −7.3 | a / a |
| K_uptake_total (mg/pot) | stover+grain | 75 | 1006 | 998 | +8 | +0.8 | a / a |

- One of the 18 OMF-MF pairs at maturity is separated by the paper's letters: K in the
  grain at 25 mg P per kg, lower under OMF (0.45 against 0.52 %).
- Every other OMF-MF pair shares a letter group: at maturity the two fertilisers are not
  separated for stover N or K, grain N, or total N and K uptake at any rate.
- Against the untreated control, all six fertilised treatments share no letter for total N
  uptake (control 308 mg per pot, letter c; fertilised treatments 381 to 432 mg per pot).
  For total K uptake every treatment, control included, sits in one letter group (a), so
  the paper's letters separate nothing there.
- Read with the tillering table: the higher shoot K uptake under OMF at tillering does not
  carry through to a higher total K uptake at maturity.

![N and K uptake and grain concentration at maturity, OMF vs MF](figures/wheat_maturity.png)

## The R analysis: the plot-level data

`data/trial_tidy.csv` holds the trial plot by plot: 516 rows of `variable`, `stage`,
`treatment`, `rep` and `value`, one row per measured value. Thirteen variables are
recorded across 22 variable-by-stage combinations: available P at the incubation sampling
(`T1`); the bases Ca, Mg and K and the micronutrients Fe, Cu, Mn and Zn at the first and
the second harvest; shoot N at three samplings; and the four yield components, head
number, head weight, seed weight and shoot weight. The untreated control has six
replicates and each fertiliser treatment three.

**`analysis.R`** (base R, nothing to install), the same trial analysed plot by plot:

1. Reads `data/trial_tidy.csv`.
2. For each variable and stage, fits a one-way analysis of variance, `value ~ treatment`,
   and keeps the p value of the treatment term.
3. Runs Tukey's HSD on that fit. The replicate numbers are unequal, so the pairwise
   standard errors are the Tukey-Kramer ones, `sqrt(MSE / 2 * (1/ni + 1/nj))`, and the p
   values come from the studentised range distribution on the ANOVA residual degrees of
   freedom.
4. Turns those pairwise comparisons into one significance letter per treatment and writes
   `results/anova_table.csv`: `variable`, `stage`, `treatment`, `n`, `mean`, `se`,
   `letter`, `anova_p`. `se` is the standard error of the mean from the pooled error mean
   square, `sqrt(MSE / n)`.

Run it from the repository root:

```bash
Rscript analysis.R
```

For each variable and stage it prints the ANOVA line (F, degrees of freedom, p) and then
the treatments in mean order with their letters, and at the end writes the 154-row table:
22 variable-by-stage combinations, seven treatments each. `aov` and `ptukey` are in
`stats`, which ships with R, so there is nothing to install and the two analyses sit side
by side without sharing a dependency.

Inside a session it also runs on data already in memory: if a data frame called `d`
exists, `source("analysis.R")` uses that frame instead of reading the file.

### What the letters mean

Treatments are sorted by mean, highest first. The highest mean opens group `a`; each
following treatment joins that group until one differs from the group's highest mean by
Tukey's honestly significant difference at alpha = 0.05, and that treatment opens the next
group. Treatments that share a letter are therefore not separated at 0.05. Two treatments
with different letters are not necessarily separated from each other either, because the
comparison is always against the group's highest mean, not pairwise. The letters are
computed for every variable and stage whether or not the ANOVA F was significant, so where
`anova_p` is above 0.05 (Ca and Zn in the second harvest, Mg in the second harvest) they
are descriptive only.

### What the plot-level analysis shows

- **Head weight and seed weight** separate strongly (p < 0.001). MG75 carries the heaviest
  heads (19.80, against 13.77 for the control) and the heaviest seed (12.53, against
  7.27). OM75 is next on both (19.70 and 11.94). For seed weight the control sits alone in
  group c, below every fertilised treatment.
- **Shoot weight** is highest under OM75, 24.87 against 20.50 for the control, with MG75
  next at 24.27. Head number does not separate at all (p = 0.44), so the gain is in the
  weight of the heads and the seed, not in how many heads the plants set.
- **Available P** at the incubation sampling is highest under OM75 (5326 ppm). The two
  lowest means are the control (2894 ppm) and MG25 (2750 ppm), and they share group b.
- **Shoot N at the first sampling** is higher in every fertilised treatment than in the
  control: 3.51 to 4.51 % in group a, against 2.76 % in group b.
- **Cu, Mn and Zn**: in the first harvest the control holds the highest Mn (1.22 mg/L) and
  Zn (0.34 mg/L). The two highest mineral rates, MG75 and OM50, sit at the bottom of the
  Mn grouping (1.04 mg/L, b), and the three organomineral rates at the bottom of the Zn
  grouping (0.22 to 0.25 mg/L, b). Cu does not separate in the first harvest (p = 0.16);
  in the second harvest the control is highest there too (0.051 mg/L, a, against 0.030 to
  0.042 mg/L for the fertilised pots).
- **K, Ca and Fe** separate at almost nothing. K in the first harvest has a significant F
  (p = 0.040) but Tukey separates no pair; Fe does not separate at either harvest.

Read next to the yield data, the lower Mn, Zn and Cu concentrations sit in the treatments
that produced the most dry matter: the control holds the highest concentration while
carrying the least biomass. That is what a dilution effect looks like, and it is the
reading these numbers support. It is not evidence that the fertilisers cut micronutrient
uptake, which would take total uptake rather than concentration.

## Limits of what this shows

- The data are treatment means, standard errors and Duncan letters copied from the paper.
  Plot-level values are not published with them, so no analysis of variance, no regression
  and no test of any other kind is calculated from them.
- A pair called separated is separated by the grouping the paper reports, at the level the
  paper used; that level is not restated in the source tables.
- Two rates of one fertiliser are not compared here beyond the tables in `results/`; the
  paper's letters describe the grouping within one measurement, which is what the pair
  table reports.
- In the R analysis every pot is one replicate and every variable and stage is its own
  one-way design. The file records no blocking and no randomisation, so neither is
  accounted for.

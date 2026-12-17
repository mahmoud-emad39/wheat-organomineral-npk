# The phosphorus story in the MSc thesis: the available P left in the soil, the
# P the wheat took up, and how much of the applied P came back.
#
# The thesis prints its phosphorus results as figures, Figures 4.1 to 4.6, not
# as tables. Every mean in data/thesis_p.csv is read off one bar of one of those
# figures, and the `figure` column names the figure and the panel it came from.
# The two places the thesis does tabulate numbers are used unchanged: Table 3.1,
# the soil the trial was grown in (data/thesis_soil.csv), and Tables 3.2 and
# 3.3, the fertilizer rates (data/thesis_design.csv).
#
# The Duncan letters are the ones printed over the bars, so a pair that shares
# no letter is separated by the test the thesis reports. No test is recomputed
# here: means read off a bar chart cannot be turned back into one.
import os
import pandas as pd
import matplotlib.pyplot as plt

# 1. Load the three files.
p = pd.read_csv("data/thesis_p.csv")
soil = pd.read_csv("data/thesis_soil.csv")
design = pd.read_csv("data/thesis_design.csv")

# 2. Two small helpers: one number, or one letter, for one treatment. The organ
#    is needed wherever the same variable was measured on more than one part of
#    the plant, as P_conc was in the shoot, the harvest rest and the grain.
def number(variable, form, rate, organ=None, column="mean"):
    rows = p[(p["variable"] == variable) & (p["form"] == form) & (p["rate_mg_kg"] == rate)]
    if organ is not None:
        rows = rows[rows["organ"] == organ]
    return rows[column].iloc[0]

def separated(variable, rate, organ=None):
    """True when OMF and MF share no Duncan letter at this rate."""
    omf = number(variable, "OMF", rate, organ, "duncan")
    mf = number(variable, "MF", rate, organ, "duncan")
    return not set(omf) & set(mf)

def letters(variable, rate, organ=None):
    return (number(variable, "OMF", rate, organ, "duncan"),
            number(variable, "MF", rate, organ, "duncan"))

# 3. The soil the wheat was grown in, Table 3.1.
print("the soil the trial was grown in, Table 3.1")
print(f"{'parameter':26s} {'value':12s} {'unit':17s} rating")
for row in soil.itertuples():
    unit = "" if pd.isna(row.unit) else row.unit
    print(f"{row.parameter:26s} {str(row.value):12s} {unit:17s} {row.rating}")
print("\nthe two that matter for phosphorus are pH 7.63 and 27% CaCO3: a calcareous")
print("soil, where applied P is fixed by calcium and Olsen P is the standard")
print("measure of what stays available to the plant.\n")

# 4. How much P each pot received, Tables 3.2 and 3.3.
pots = design[design["experiment"] == "II"]
print("P applied in the pot experiment, Table 3.3 (3 kg pots)")
print(f"{'fertilizer':12s} {'rate mg/kg':11s} {'P mg/pot':9s} {'fertilizer mg/pot':18s}")
for row in pots.itertuples():
    print(f"{row.fertilizer:12s} {row.rate_mg_kg:11d} {row.p_mg_per_pot:9.2f} "
          f"{row.fertilizer_mg_per_pot:18d}")
print("\nTable 3.2 gives the same rates for the 250 g incubation containers: 6.25,")
print("12.50 and 18.75 mg P per container, that is 64, 128 and 193 mg of OMF and")
print("34, 68 and 102 mg of TSP.\n")

# 5. Available P in the soil, Figure 4.1.
print("available P (Olsen) after 45 and 90 days of incubation, Figure 4.1")
print(f"{'sampling':9s} {'rate':4s} {'OMF':7s} {'MF':7s} {'OMF-MF':8s} {'percent':8s} "
      f"{'duncan':8s} separated")
pairs = 0
found = 0
for variable, sampling in [("olsen_p_45d", "45 days"), ("olsen_p_90d", "90 days")]:
    for rate in [25, 50, 75]:
        omf = number(variable, "OMF", rate)
        mf = number(variable, "MF", rate)
        difference = omf - mf
        percent = 100 * difference / mf
        omf_letter, mf_letter = letters(variable, rate)
        yes = separated(variable, rate)
        pairs = pairs + 1
        found = found + 1 if yes else found
        print(f"{sampling:9s} {rate:4d} {omf:7.1f} {mf:7.1f} {difference:8.1f} {percent:8.1f} "
              f"{omf_letter + '/' + mf_letter:8s} {'yes' if yes else 'no'}")
print(f"\n{found} of the {pairs} OMF-MF pairs are separated by the printed letters.")

print("\nhow the Olsen P moved between the two samplings, Figure 4.1")
print(f"{'treatment':12s} {'45 days':8s} {'90 days':8s} {'change':8s}")
for form, rate in [("none", 0), ("OMF", 25), ("MF", 25), ("OMF", 50), ("MF", 50),
                   ("OMF", 75), ("MF", 75)]:
    first = number("olsen_p_45d", form, rate)
    second = number("olsen_p_90d", form, rate)
    label = "Control" if form == "none" else f"{form}_{rate}"
    print(f"{label:12s} {first:8.1f} {second:8.1f} {second - first:+8.1f}")
print("")

# 6. P in the plant at tillering, Figure 4.4.
print("P in the shoot at tillering, Figure 4.4")
print(f"{'variable':12s} {'rate':4s} {'OMF':8s} {'MF':8s} {'OMF-MF':8s} {'percent':8s} "
      f"{'duncan':8s} separated")
for variable, digits in [("P_conc", 3), ("P_uptake", 2)]:
    for rate in [25, 50, 75]:
        omf = number(variable, "OMF", rate, "shoot")
        mf = number(variable, "MF", rate, "shoot")
        difference = omf - mf
        percent = 100 * difference / mf
        omf_letter, mf_letter = letters(variable, rate, "shoot")
        print(f"{variable:12s} {rate:4d} {omf:8.{digits}f} {mf:8.{digits}f} "
              f"{difference:8.{digits}f} {percent:8.1f} {omf_letter + '/' + mf_letter:8s} "
              f"{'yes' if separated(variable, rate, 'shoot') else 'no'}")
print("")

# 7. P at maturity, Figures 4.5 and 4.6.
measurements = [("P_conc", "stover", "P in the harvest rest (%)", 3),
                ("P_conc", "grain", "P in the grain (%)", 3),
                ("P_content", "stover", "P in the harvest rest (mg/pot)", 2),
                ("P_content", "grain", "P in the grain (mg/pot)", 2),
                ("P_uptake_total", "stover_plus_grain", "total P uptake (mg/pot)", 2)]

print("P at maturity, Figures 4.5 and 4.6")
print(f"{'measurement':32s} {'rate':4s} {'OMF':8s} {'MF':8s} {'OMF-MF':8s} {'percent':8s} "
      f"{'duncan':8s} separated")
for variable, organ, label, digits in measurements:
    for rate in [25, 50, 75]:
        omf = number(variable, "OMF", rate, organ)
        mf = number(variable, "MF", rate, organ)
        difference = omf - mf
        percent = 100 * difference / mf
        omf_letter, mf_letter = letters(variable, rate, organ)
        print(f"{label:32s} {rate:4d} {omf:8.{digits}f} {mf:8.{digits}f} "
              f"{difference:8.{digits}f} {percent:8.1f} {omf_letter + '/' + mf_letter:8s} "
              f"{'yes' if separated(variable, rate, organ) else 'no'}")
print("")

# 8. How much of the applied P came back in the crop. Apparent recovery is the
#    extra P the crop took up over the untreated control, as a percentage of the
#    P that was applied to the pot. The control is the reference, so nothing is
#    recovered where no P was applied.
control_uptake = number("P_uptake_total", "none", 0)
print("apparent recovery of the applied P, from the total uptake of Figure 4.6 C")
print("and the P applied in Table 3.3")
print(f"{'rate':4s} {'P applied':10s} {'OMF %':8s} {'MF %':8s} {'OMF-MF':8s}")
rows = []
for rate in [25, 50, 75]:
    applied = pots[(pots["form"] == "OMF") &
                   (pots["rate_mg_kg"] == rate)]["p_mg_per_pot"].iloc[0]
    omf = 100 * (number("P_uptake_total", "OMF", rate) - control_uptake) / applied
    mf = 100 * (number("P_uptake_total", "MF", rate) - control_uptake) / applied
    rows.append({"rate_mg_kg": rate,
                 "p_applied_mg_per_pot": applied,
                 "omf_recovery_percent": round(omf, 1),
                 "mf_recovery_percent": round(mf, 1),
                 "omf_minus_mf": round(omf - mf, 1)})
    print(f"{rate:4d} {applied:10.0f} {omf:8.1f} {mf:8.1f} {omf - mf:8.1f}")
recovery = pd.DataFrame(rows)
print(f"\nthe untreated control took up {control_uptake:.2f} mg P per pot.")
print("Both fertilisers recover less of the applied P as the rate goes up, and the")
print("gap between them is widest where the rate is lowest.\n")

# 9. A check on the figures, using two relations the thesis works with itself:
#    uptake is concentration times dry weight, and the total is the harvest rest
#    plus the grain. The two sides of each check are read from different figures,
#    so they only agree if the bars were read correctly.
print("check: shoot P uptake against shoot P concentration times shoot dry weight")
print(f"{'treatment':12s} {'printed':9s} {'calculated':11s} {'difference':10s}")
for form, rate in [("none", 0), ("OMF", 25), ("MF", 25), ("OMF", 50), ("MF", 50),
                   ("OMF", 75), ("MF", 75)]:
    printed = number("P_uptake", form, rate, "shoot")
    calculated = number("P_conc", form, rate, "shoot") / 100 * number("dw_shoot", form, rate) * 1000
    label = "Control" if form == "none" else f"{form}_{rate}"
    print(f"{label:12s} {printed:9.2f} {calculated:11.2f} {printed - calculated:+10.2f}")

print("\ncheck: total P uptake against harvest rest plus grain")
print(f"{'treatment':12s} {'printed':9s} {'calculated':11s} {'difference':10s}")
for form, rate in [("none", 0), ("OMF", 25), ("MF", 25), ("OMF", 50), ("MF", 50),
                   ("OMF", 75), ("MF", 75)]:
    printed = number("P_uptake_total", form, rate)
    calculated = (number("P_content", form, rate, "stover") +
                  number("P_content", form, rate, "grain"))
    label = "Control" if form == "none" else f"{form}_{rate}"
    print(f"{label:12s} {printed:9.2f} {calculated:11.2f} {printed - calculated:+10.2f}")
print("")

# 10. Write the two result tables.
os.makedirs("results", exist_ok=True)
table = [("olsen_p_45d", "soil", "Olsen P after 45 days", 1, "unlabelled"),
         ("olsen_p_90d", "soil", "Olsen P after 90 days", 1, "unlabelled"),
         ("dw_shoot", "shoot", "shoot dry weight", 2, "g_per_pot"),
         ("dw_stover", "stover", "harvest rest dry weight", 1, "g_per_pot"),
         ("dw_grain", "grain", "grain dry weight", 2, "g_per_pot"),
         ("P_conc", "shoot", "P in the shoot", 3, "percent"),
         ("P_uptake", "shoot", "P uptake in the shoot", 2, "mg_per_pot"),
         ("P_conc", "stover", "P in the harvest rest", 3, "percent"),
         ("P_conc", "grain", "P in the grain", 3, "percent"),
         ("P_content", "stover", "P content of the harvest rest", 2, "mg_per_pot"),
         ("P_content", "grain", "P content of the grain", 2, "mg_per_pot"),
         ("P_uptake_total", "stover_plus_grain", "total P uptake", 2, "mg_per_pot")]

rows = []
for variable, organ, label, digits, unit in table:
    for rate in [25, 50, 75]:
        omf = number(variable, "OMF", rate, organ, "mean")
        mf = number(variable, "MF", rate, organ, "mean")
        omf_letter, mf_letter = letters(variable, rate, organ)
        difference = round(omf - mf, 3)
        rows.append({"measurement": label,
                     "figure": p[(p["variable"] == variable) &
                                 (p["organ"] == organ)]["figure"].iloc[0],
                     "unit": unit,
                     "rate_mg_kg": rate,
                     "omf_mean": omf,
                     "omf_duncan": omf_letter,
                     "mf_mean": mf,
                     "mf_duncan": mf_letter,
                     "omf_minus_mf": difference,
                     "percent_of_mf": round(100 * difference / mf, 1),
                     "separated_by_duncan": "no" if set(omf_letter) & set(mf_letter) else "yes"})
omf_vs_mf = pd.DataFrame(rows)
omf_vs_mf.to_csv("results/thesis_omf_vs_mf.csv", index=False)
recovery.to_csv("results/p_recovery.csv", index=False)
print(f"{len(omf_vs_mf)} OMF-MF comparisons written to results/thesis_omf_vs_mf.csv")
print(f"{len(recovery)} recovery rows written to results/p_recovery.csv")

# 11. Draw one figure with six panels: the soil P at both samplings, the shoot at
#     tillering, the total at maturity, and the recovery of the applied P.
os.makedirs("figures", exist_ok=True)
fig, axes = plt.subplots(2, 3, figsize=(11, 6.5))
panels = [("olsen_p_45d", "soil", "Olsen P after 45 days (Figure 4.1 A)",
           "Olsen P in the soil"),
          ("olsen_p_90d", "soil", "Olsen P after 90 days (Figure 4.1 B)",
           "Olsen P in the soil"),
          ("P_conc", "shoot", "P in the shoot at tillering (Figure 4.4 A)",
           "P in the shoot (%)"),
          ("P_uptake", "shoot", "P uptake in the shoot at tillering (Figure 4.4 B)",
           "P taken up (mg per pot)"),
          ("P_uptake_total", "stover_plus_grain", "Total P uptake at maturity (Figure 4.6 C)",
           "P taken up (mg per pot)")]

for axis, (variable, organ, title, ylabel) in zip(axes.flat, panels):
    for form, colour in [("OMF", "#1f6f8b"), ("MF", "#c46b28")]:
        part = p[(p["variable"] == variable) & (p["organ"] == organ) &
                 (p["form"] == form)].sort_values("rate_mg_kg")
        axis.plot(part["rate_mg_kg"], part["mean"], marker="o", color=colour, label=form)
    control = p[(p["variable"] == variable) & (p["organ"] == organ) &
                (p["form"] == "none")]
    axis.plot(control["rate_mg_kg"], control["mean"], marker="s", color="grey", label="no P")
    axis.set_title(title, fontsize=9)
    axis.set_ylabel(ylabel, fontsize=9)
    axis.set_xlabel("P applied (mg per kg soil)", fontsize=9)
    axis.set_xticks([0, 25, 50, 75])
    axis.tick_params(labelsize=9)
    axis.grid(alpha=0.3)

axis = axes[1][2]
for column, colour, label in [("omf_recovery_percent", "#1f6f8b", "OMF"),
                              ("mf_recovery_percent", "#c46b28", "MF")]:
    axis.plot(recovery["rate_mg_kg"], recovery[column], marker="o", color=colour, label=label)
axis.set_title("Apparent recovery of the applied P", fontsize=9)
axis.set_ylabel("Recovered (% of P applied)", fontsize=9)
axis.set_xlabel("P applied (mg per kg soil)", fontsize=9)
axis.set_xticks([25, 50, 75])
axis.tick_params(labelsize=9)
axis.grid(alpha=0.3)

axes[0][0].legend(frameon=False, fontsize=9)
fig.suptitle("Phosphorus in the organomineral (OMF) and mineral (MF) treatments, MSc thesis\n"
             "Means read off Figures 4.1 to 4.6; recovery calculated from Figure 4.6 C "
             "and Table 3.3",
             fontsize=10)
fig.tight_layout()
fig.savefig("figures/thesis_phosphorus.png", dpi=200)
print("figure written")

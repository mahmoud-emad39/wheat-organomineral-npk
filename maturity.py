# Compare the two fertilisers at maturity in the 2023 wheat experiment.
# Every number used here is printed in the paper's Tables 3 and 4.
import os
import pandas as pd
import matplotlib.pyplot as plt

# 1. Load the tidy data file.
data = pd.read_csv("data/wheat_npk.csv")

# 2. Keep the results measured at maturity (Tables 3 and 4).
maturity = data[data["sampling"] == "maturity_150d"]

# 3. A small helper: return one number for one treatment.
def number(variable, organ, form, rate, column="mean"):
    row = maturity[(maturity["variable"] == variable) &
                   (maturity["organ"] == organ) &
                   (maturity["form"] == form) &
                   (maturity["rate_mg_kg"] == rate)]
    return row[column].iloc[0]

# 4. The six things measured at maturity, and where each was measured.
measurements = [("N_conc", "stover", "N in the stover (%)"),
                ("K_conc", "stover", "K in the stover (%)"),
                ("N_conc", "grain", "N in the grain (%)"),
                ("K_conc", "grain", "K in the grain (%)"),
                ("N_uptake_total", "stover_plus_grain", "N taken up (mg per pot)"),
                ("K_uptake_total", "stover_plus_grain", "K taken up (mg per pot)")]

# 5. Compare OMF against MF at each P rate, absolute and as a percentage.
#    The two Duncan letters are printed so it is clear whether the paper's own
#    test separated the pair: a pair that shares no letter is separated.
print("variable          organ             rate  OMF     MF      OMF-MF  percent  duncan")
separated = 0
pairs = 0
for variable, organ, label in measurements:
    for rate in [25, 50, 75]:
        omf = number(variable, organ, "OMF", rate)
        mf = number(variable, organ, "MF", rate)
        difference = omf - mf
        percent = 100 * difference / mf
        omf_letter = number(variable, organ, "OMF", rate, "duncan")
        mf_letter = number(variable, organ, "MF", rate, "duncan")
        pairs = pairs + 1
        if not set(omf_letter) & set(mf_letter):
            separated = separated + 1
        print(f"{variable:16s} {organ:17s} {rate:4d}  {omf:6.2f}  {mf:6.2f}  "
              f"{difference:6.2f}  {percent:6.1f}  {omf_letter}/{mf_letter}")

if separated == 1:
    print(f"\n1 of the {pairs} OMF-MF pairs at maturity is separated by the paper's")
else:
    print(f"\n{separated} of the {pairs} OMF-MF pairs at maturity are separated by the paper's")
print("Duncan letters, that is the two treatments share no letter. Every other")
print("pair sits in a shared letter group.")

# 6. How the untreated control sits against the fertilised treatments.
print("\nthe untreated control against the fertilised treatments, total uptake at maturity")
for variable, organ, label in measurements[4:]:
    rows = maturity[(maturity["variable"] == variable) & (maturity["organ"] == organ)]
    control = rows[rows["form"] == "none"].iloc[0]
    treated = rows[rows["form"] != "none"]
    shared = treated[treated["duncan"].apply(lambda letters: bool(set(letters) & set(control["duncan"])))]
    print(f"{label:26s} control {control['mean']:6.2f} ({control['duncan']}); "
          f"{len(treated) - len(shared)} of {len(treated)} fertilised treatments share no letter with it")

# 7. Draw one figure with four panels.
os.makedirs("figures", exist_ok=True)
fig, axes = plt.subplots(2, 2, figsize=(9, 7))
panels = [("N_uptake_total", "stover_plus_grain", "Nitrogen taken up (mg per pot)"),
          ("K_uptake_total", "stover_plus_grain", "Potassium taken up (mg per pot)"),
          ("N_conc", "grain", "Nitrogen in the grain (%)"),
          ("K_conc", "grain", "Potassium in the grain (%)")]

for axis, (variable, organ, title) in zip(axes.flat, panels):
    for form, colour in [("OMF", "#1f6f8b"), ("MF", "#c46b28")]:
        part = maturity[(maturity["variable"] == variable) &
                        (maturity["organ"] == organ) &
                        (maturity["form"] == form)].sort_values("rate_mg_kg")
        axis.errorbar(part["rate_mg_kg"], part["mean"], yerr=part["se"],
                      marker="o", capsize=3, color=colour, label=form)
    control = maturity[(maturity["variable"] == variable) &
                       (maturity["organ"] == organ) &
                       (maturity["form"] == "none")]
    axis.errorbar(control["rate_mg_kg"], control["mean"], yerr=control["se"],
                  marker="s", color="grey", capsize=3, label="no P")
    axis.set_title(title, fontsize=10)
    axis.set_xlabel("P applied (mg per kg soil)", fontsize=9)
    axis.tick_params(labelsize=9)
    axis.grid(alpha=0.3)

axes[0][0].legend(frameon=False, fontsize=9)
fig.suptitle("Wheat at maturity (150 days): organomineral (OMF) vs mineral (MF) phosphorus\n"
             "Means and standard errors from Erenoglu et al. 2023, Tables 3 and 4",
             fontsize=10)
fig.tight_layout()
fig.savefig("figures/wheat_maturity.png", dpi=200)
print("\nfigure written")

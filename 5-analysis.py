# Compare the two fertilisers in the 2023 wheat experiment.
# Every number used here is printed in the paper's Tables 2, 3 and 4.
import os
import pandas as pd
import matplotlib.pyplot as plt

# 1. Load the tidy data file.
data = pd.read_csv("data/wheat_npk.csv")

# 2. Keep the results measured in the shoot at tillering (Table 2).
shoot = data[(data["sampling"] == "tillering_45d") & (data["organ"] == "shoot")]

# 3. A small helper: return one number for one treatment.
def number(variable, form, rate, column="mean"):
    row = shoot[(shoot["variable"] == variable) &
                (shoot["form"] == form) &
                (shoot["rate_mg_kg"] == rate)]
    return row[column].iloc[0]

# 4. Compare OMF against MF at each P rate, absolute and as a percentage.
print("variable  rate  OMF     MF      OMF-MF  percent")
for variable in ["N_conc", "K_conc", "N_uptake", "K_uptake"]:
    for rate in [25, 50, 75]:
        omf = number(variable, "OMF", rate)
        mf = number(variable, "MF", rate)
        difference = omf - mf
        percent = 100 * difference / mf
        print(f"{variable:9s} {rate:4d}  {omf:6.2f}  {mf:6.2f}  {difference:6.2f}  {percent:6.1f}")

# 5. Draw one figure with two panels.
os.makedirs("figures", exist_ok=True)
fig, axes = plt.subplots(1, 2, figsize=(8, 4))
panels = [("N_conc", "Nitrogen in the shoot (%)"),
          ("N_uptake", "Nitrogen taken up (mg per pot)")]

for axis, (variable, title) in zip(axes, panels):
    for form, colour in [("OMF", "#1f6f8b"), ("MF", "#c46b28")]:
        part = shoot[(shoot["variable"] == variable) &
                     (shoot["form"] == form)].sort_values("rate_mg_kg")
        axis.errorbar(part["rate_mg_kg"], part["mean"], yerr=part["se"],
                      marker="o", capsize=3, color=colour, label=form)
    control = shoot[(shoot["variable"] == variable) & (shoot["form"] == "none")]
    axis.errorbar(control["rate_mg_kg"], control["mean"], yerr=control["se"],
                  marker="s", color="grey", capsize=3, label="no P")
    axis.set_title(title, fontsize=10)
    axis.set_xlabel("P applied (mg per kg soil)", fontsize=9)
    axis.tick_params(labelsize=9)
    axis.grid(alpha=0.3)

axes[0].set_ylim(2.5, 4.45)
axes[0].legend(frameon=False, fontsize=9)
fig.suptitle("Wheat at tillering: organomineral (OMF) vs mineral (MF) phosphorus\n"
             "Means and standard errors from Erenoglu et al. 2023, Table 2",
             fontsize=10)
fig.tight_layout()
fig.savefig("figures/wheat_npk.png", dpi=200)
print("figure written")

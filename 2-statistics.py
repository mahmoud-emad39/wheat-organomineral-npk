# Build the complete statistics tables for the 2023 wheat experiment.
# The data file holds the treatment means, standard errors and Duncan grouping
# letters printed in the paper's Tables 2, 3 and 4. Nothing here recomputes a
# test, because treatment means and standard errors on their own cannot be
# turned back into one; every statement about separation therefore comes from
# the paper's own Duncan letters.
import os
import pandas as pd

# 1. Load the tidy data file.
data = pd.read_csv("data/wheat_npk.csv")

# 2. One label per measured variable, so the three tables can be read together.
data["measurement"] = data["variable"] + " in " + data["organ"]

# 3. Table 1: every treatment mean, exactly as the paper prints it.
means = data[["table", "sampling", "measurement", "treatment", "form",
              "rate_mg_kg", "unit", "mean", "se", "duncan"]].rename(
    columns={"mean": "mean_value", "se": "standard_error"})

# 4. Table 2: every pair of treatments inside one measurement. The difference
#    is the first treatment minus the second, and the percent is that
#    difference as a percentage of the second treatment's mean.
rows = []
for measurement, group in data.groupby("measurement", sort=False):
    records = group.to_dict("records")
    for i in range(len(records)):
        for j in range(i + 1, len(records)):
            first, second = records[i], records[j]
            difference = round(first["mean"] - second["mean"], 2)
            percent = round(100 * difference / second["mean"], 1)
            rows.append({"measurement": measurement,
                         "unit": first["unit"],
                         "treatment_a": first["treatment"],
                         "treatment_b": second["treatment"],
                         "mean_a": first["mean"],
                         "mean_b": second["mean"],
                         "difference": difference,
                         "percent_of_b": percent,
                         "duncan_a": first["duncan"],
                         "duncan_b": second["duncan"],
                         "separated_by_duncan":
                             "no" if set(first["duncan"]) & set(second["duncan"]) else "yes"})
pairs = pd.DataFrame(rows)

# 5. Table 3: the comparison the paper is about, OMF against MF at equal P rate.
rows = []
for measurement, group in data.groupby("measurement", sort=False):
    for rate in [25, 50, 75]:
        omf = group[(group["form"] == "OMF") & (group["rate_mg_kg"] == rate)].iloc[0]
        mf = group[(group["form"] == "MF") & (group["rate_mg_kg"] == rate)].iloc[0]
        difference = round(omf["mean"] - mf["mean"], 2)
        rows.append({"measurement": measurement,
                     "stage": "tillering" if omf["sampling"] == "tillering_45d" else "maturity",
                     "unit": omf["unit"],
                     "rate_mg_kg": rate,
                     "omf_mean": omf["mean"],
                     "omf_se": omf["se"],
                     "omf_duncan": omf["duncan"],
                     "mf_mean": mf["mean"],
                     "mf_se": mf["se"],
                     "mf_duncan": mf["duncan"],
                     "omf_minus_mf": difference,
                     "percent_of_mf": round(100 * difference / mf["mean"], 1),
                     "separated_by_duncan":
                         "no" if set(omf["duncan"]) & set(mf["duncan"]) else "yes"})
omf_vs_mf = pd.DataFrame(rows)

# 6. Write the three tables out.
os.makedirs("results", exist_ok=True)
means.to_csv("results/treatment_means.csv", index=False)
pairs.to_csv("results/pairwise_treatments.csv", index=False)
omf_vs_mf.to_csv("results/omf_vs_mf.csv", index=False)

# 7. Print the treatment means, one measurement at a time.
print("Every treatment mean, standard error and Duncan letter in the paper\n")
for measurement, group in means.groupby("measurement", sort=False):
    print(f"{measurement} ({group['unit'].iloc[0]})")
    print("  treatment     mean      se  duncan")
    for row in group.itertuples():
        print(f"  {row.treatment:12s} {row.mean_value:6.2f}  {row.standard_error:5.2f}  {row.duncan}")
    print("")

# 8. Print how many pairs the paper's letters separate, measurement by measurement.
print("OMF against MF at equal P rate, and pairs separated by the Duncan letters")
print("measurement                        pairs  separated")
for measurement, group in omf_vs_mf.groupby("measurement", sort=False):
    separated = (group["separated_by_duncan"] == "yes").sum()
    print(f"{measurement:34s} {len(group):5d}  {separated:9d}")

print(f"\n{len(means)} treatment means written to results/treatment_means.csv")
print(f"{len(pairs)} treatment pairs written to results/pairwise_treatments.csv")
print(f"{len(omf_vs_mf)} OMF-MF comparisons written to results/omf_vs_mf.csv")

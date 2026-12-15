"""
Prodigy InfoTech - Data Science Internship
Author: PREETHI K H (preethikh2007@gmail.com)
Task 01: Bar chart / histogram to visualize the distribution of a
categorical or continuous variable.

Dataset : World Bank, Total Population (SP.POP.TOTL), 1960-2024
Variables analysed
  * Continuous  : country population (2024)       -> histogram (raw + log10)
  * Categorical : World Bank income group         -> bar chart (country count)
  * Categorical : World Bank region               -> bar chart (country count, population share)
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
OUT = BASE / "outputs"
OUT.mkdir(exist_ok=True)

YEAR = "2024"
sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams["figure.dpi"] = 110


# ----------------------------------------------------------------------
# 1. Load and clean
# ----------------------------------------------------------------------
pop = pd.read_csv(DATA / "API_SP.POP.TOTL_DS2_en_csv_v2_38144.csv", skiprows=4)
meta = pd.read_csv(DATA / "Metadata_Country_API_SP.POP.TOTL_DS2_en_csv_v2_38144.csv")
pop = pop.loc[:, ~pop.columns.str.startswith("Unnamed")]
meta = meta.loc[:, ~meta.columns.str.startswith("Unnamed")]

df = pop.merge(meta[["Country Code", "Region", "IncomeGroup"]], on="Country Code", how="left")

# Aggregates (World, "Low income", "Euro area", ...) have no Region -> drop them,
# otherwise they would double-count populations.
countries = df[df["Region"].notna()].copy()
countries = countries.dropna(subset=[YEAR])
countries[YEAR] = countries[YEAR].astype(float)

print("Raw rows (incl. aggregates):", len(df))
print("Real countries/economies   :", len(countries))
print("Missing values in", YEAR, "   :", int(df[df['Region'].notna()][YEAR].isna().sum()))

# ----------------------------------------------------------------------
# 2. Descriptive statistics (continuous variable)
# ----------------------------------------------------------------------
s = countries[YEAR]
stats = s.describe(percentiles=[.25, .5, .75, .9]).to_frame("population")
stats.loc["skewness"] = s.skew()
stats.loc["log10 skewness"] = np.log10(s).skew()
stats.to_csv(OUT / "summary_statistics.csv")
print("\n", stats.round(2))

# ----------------------------------------------------------------------
# 3. Histogram - continuous variable (population)
# ----------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

axes[0].hist(s / 1e6, bins=40, color="#4C72B0", edgecolor="white")
axes[0].axvline(s.median() / 1e6, color="crimson", ls="--", label=f"Median = {s.median()/1e6:.1f}M")
axes[0].axvline(s.mean() / 1e6, color="darkorange", ls="--", label=f"Mean = {s.mean()/1e6:.1f}M")
axes[0].set_title(f"Distribution of country population, {YEAR} (raw scale)")
axes[0].set_xlabel("Population (millions)")
axes[0].set_ylabel("Number of countries")
axes[0].legend()

axes[1].hist(np.log10(s), bins=30, color="#55A868", edgecolor="white")
axes[1].axvline(np.log10(s.median()), color="crimson", ls="--", label="Median")
axes[1].set_title(f"Distribution of country population, {YEAR} (log10 scale)")
axes[1].set_xlabel("log10(Population)   [5 = 100k, 6 = 1M, 7 = 10M, 8 = 100M]")
axes[1].set_ylabel("Number of countries")
axes[1].legend()

fig.tight_layout()
fig.savefig(OUT / "01_population_histogram.png")
plt.close(fig)

# ----------------------------------------------------------------------
# 4. Bar chart - categorical variable: income group
# ----------------------------------------------------------------------
order = ["Low income", "Lower middle income", "Upper middle income", "High income"]
inc = countries["IncomeGroup"].value_counts().reindex(order)

fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(inc.index, inc.values, color=sns.color_palette("viridis", 4), edgecolor="white")
ax.bar_label(bars, padding=3)
ax.set_title("Number of countries by World Bank income group")
ax.set_ylabel("Number of countries")
ax.set_xlabel("")
plt.setp(ax.get_xticklabels(), rotation=15)
fig.tight_layout()
fig.savefig(OUT / "02_income_group_bar.png")
plt.close(fig)

# ----------------------------------------------------------------------
# 5. Bar chart - categorical variable: region (count vs population share)
# ----------------------------------------------------------------------
reg = countries.groupby("Region").agg(n=("Country Code", "count"), pop=(YEAR, "sum"))
reg["pop_share"] = reg["pop"] / reg["pop"].sum() * 100
reg = reg.sort_values("n")

fig, axes = plt.subplots(1, 2, figsize=(14, 5), sharey=True)
axes[0].barh(reg.index, reg["n"], color="#4C72B0")
axes[0].set_title("Countries per region")
axes[0].set_xlabel("Number of countries")
for i, v in enumerate(reg["n"]):
    axes[0].text(v + 0.5, i, str(v), va="center")

axes[1].barh(reg.index, reg["pop_share"], color="#C44E52")
axes[1].set_title(f"Share of world population per region, {YEAR}")
axes[1].set_xlabel("% of total population")
for i, v in enumerate(reg["pop_share"]):
    axes[1].text(v + 0.3, i, f"{v:.1f}%", va="center")

fig.tight_layout()
fig.savefig(OUT / "03_region_bars.png")
plt.close(fig)
reg.round(2).to_csv(OUT / "region_summary.csv")

# ----------------------------------------------------------------------
# 6. Top 10 most populous countries
# ----------------------------------------------------------------------
top = countries.nlargest(10, YEAR).sort_values(YEAR)
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(top["Country Name"], top[YEAR] / 1e6, color="#8172B2")
ax.bar_label(bars, fmt="%.0f M", padding=3)
ax.set_title(f"Top 10 most populous countries, {YEAR}")
ax.set_xlabel("Population (millions)")
fig.tight_layout()
fig.savefig(OUT / "04_top10_countries.png")
plt.close(fig)
top.sort_values(YEAR, ascending=False)[["Country Name", YEAR]].to_csv(OUT / "top10_countries.csv", index=False)

# ----------------------------------------------------------------------
# 7. Distribution over time: how skewed was it in 1960 vs 2024?
# ----------------------------------------------------------------------
c60 = countries.dropna(subset=["1960"])
fig, ax = plt.subplots(figsize=(9, 5))
ax.hist(np.log10(c60["1960"].astype(float)), bins=30, alpha=.6, label="1960", color="#DD8452")
ax.hist(np.log10(s), bins=30, alpha=.6, label=YEAR, color="#4C72B0")
ax.set_title("Population distribution of countries: 1960 vs " + YEAR + " (log10 scale)")
ax.set_xlabel("log10(Population)")
ax.set_ylabel("Number of countries")
ax.legend()
fig.tight_layout()
fig.savefig(OUT / "05_distribution_1960_vs_2024.png")
plt.close(fig)

print("\nCharts and tables saved to:", OUT)

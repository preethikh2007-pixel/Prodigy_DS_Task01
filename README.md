# Task 01 – Distribution of Population (Bar Chart & Histogram)

**Prodigy InfoTech – Data Science Internship**

**Submitted by:** PREETHI K H
**Email:** preethikh2007@gmail.com

## 1. Objective
Create a bar chart or histogram to visualize the distribution of a categorical or continuous variable.
This project does both, using the World Bank *Total Population* dataset (1960–2024):

| Variable | Type | Chart |
|---|---|---|
| Country population (2024) | Continuous | Histogram (raw and log10 scale) |
| World Bank income group | Categorical | Bar chart |
| World Bank region | Categorical | Horizontal bar charts (count and population share) |

## 2. Dataset
Source: https://github.com/Prodigy-InfoTech/data-science-datasets/tree/main/Task%201
(original: https://data.worldbank.org/indicator/SP.POP.TOTL)

- `API_SP.POP.TOTL_...csv` – population per country per year, 1960–2024 (266 rows)
- `Metadata_Country_...csv` – region and income group per country code

## 3. Method
1. Load both files, merge on `Country Code`.
2. **Remove aggregates.** The file also contains groupings such as *World*, *Euro area* and *Low income*. They have no `Region`, so rows without a region were dropped. Without this, populations would be double-counted. 266 rows → **217 real countries/economies**.
3. No missing 2024 values among the 217 countries. 2 economies have no income group assigned, so the income-group bar chart covers 215.
4. Compute summary statistics and skewness.
5. Plot histograms and bar charts (matplotlib + seaborn).

## 4. Results
Charts are in `outputs/`.

| File | Description |
|---|---|
| `01_population_histogram.png` | Population histogram, raw vs log10 |
| `02_income_group_bar.png` | Countries per income group |
| `03_region_bars.png` | Countries per region vs share of world population |
| `04_top10_countries.png` | 10 most populous countries |
| `05_distribution_1960_vs_2024.png` | Distribution shift, 1960 vs 2024 |
| `summary_statistics.csv`, `region_summary.csv`, `top10_countries.csv` | Tables |

### Key findings
- **Population is extremely right-skewed.** Median country size is **6.6 M**, but the mean is **37.4 M** (skewness ≈ 8.8). The raw histogram is a single spike because India and China (~1.4 B each) stretch the axis.
- **A log10 transform fixes this** (skewness ≈ −0.45) and reveals a broad, roughly bell-shaped distribution centred around 5–10 M people. A small cluster of tiny states/islands (~40k) is also visible.
- **Income groups:** High income is the largest group (86 countries), then Upper-middle (54), Lower-middle (50) and Low income (25).
- **Count ≠ people.** Europe & Central Asia has the most countries (58) but only 11.4 % of the population. East Asia & Pacific (37 countries) holds 29.1 % and South Asia (just 6 countries) holds 20.7 %.
- **Top 10 most populous:** India, China, United States, Indonesia, Pakistan, Nigeria, Brazil, Bangladesh, Russian Federation, Ethiopia.

## 5. Conclusion
Counting countries and counting people give very different pictures. Population is a heavy-tailed variable, so a log scale is the right tool for visualizing its distribution, while bar charts by category show how regions and income groups differ in number of countries versus share of people.

## 6. How to run
```bash
pip install -r requirements.txt
python analysis.py
```
Outputs are written to the `outputs/` folder.

## 7. Tools
Python 3, pandas, NumPy, matplotlib, seaborn.

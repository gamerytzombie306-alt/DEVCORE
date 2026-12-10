---
name: sigma-data-analysis
description: Dataset analysis, statistical experiments, visualization, hypothesis testing, uncertainty quantification, reproducible computational notebooks.
license: MIT
compatibility: OpenCode, AntiGem, agent-skills
metadata:
  devcore/category: ai-agents
  devcore/version: 1.0.0
---

# SIGMA Data Analysis

Use for any task involving data: cleaning, exploration, statistical analysis, experiments, visualization, modelling, reporting. Emphasis on reproducibility, uncertainty quantification, and not overclaiming.

## When to use this skill

- "Analyse this CSV and find patterns"
- "Run an A/B test and calculate significance"
- "Build a predictive model for X"
- "Visualise the distribution of Y"
- "Clean and merge these datasets"
- "Design an experiment with proper power"

Do not use it for simple lookups or one-off calculations a spreadsheet handles.

## Prerequisites

- SIGMA runtime
- Python with: pandas, numpy, scipy, statsmodels, matplotlib, seaborn, plotly, scikit-learn, jupyter
- Optional: R, Julia, DuckDB, Polars
- Data files (CSV, Parquet, JSON, SQLite, database connection)

## Workflow

### 1. Define the Question

```
Research question: <falsifiable, specific>
Hypothesis: <null and alternative>
Metrics: <primary, secondary>
Success criteria: <effect size, p-value threshold, confidence level>
```

**Example:**
- Question: "Does the new onboarding flow increase D1 retention?"
- H₀: No difference in D1 retention between control and variant
- H₁: Variant D1 retention ≥ 3% absolute improvement
- Metric: D1 retention rate (return within 24h)
- α = 0.05, power = 0.8, minimum detectable effect = 3%

### 2. Data Acquisition & Provenance

For every dataset:
- Source (URL, database, API, file)
- Collection date range
- Schema (columns, types, constraints)
- Known issues (missing, biases, sampling method)
- Licence / usage rights
- **Hash:** `sha256sum data.csv` → record in memory

```bash
sigma memory put --layer knowledge --key "data:<name>" \
  --content "source: <url>, sha256: <hash>, schema: <json>, collected: <date>, licence: <licence>" \
  --tags "data,provenance"
```

### 3. Exploration (EDA)

**Automated profile:**
```python
import pandas as pd
df = pd.read_parquet("data.parquet")
print(df.info())
print(df.describe(include="all"))
print(df.isnull().sum())
print(df.nunique())
```

**Key checks:**
- [ ] Row count matches expectation
- [ ] Column types correct (dates parsed, categories categorical)
- [ ] Missing data pattern (MCAR, MAR, MNAR)
- [ ] Outliers (IQR, z-score, domain knowledge)
- [ ] Duplicates (exact and fuzzy)
- [ ] Target distribution (class balance, skew)
- [ ] Time series: gaps, seasonality, trend

**Visualise:**
- Histograms / KDE for continuous
- Bar plots for categorical
- Correlation heatmap (numeric)
- Pair plots (small feature sets)
- Time series plots

### 4. Cleaning & Transformation

**Document every step** (reproducible pipeline):

```python
# pipeline.py - pure functions, tested
def clean_raw(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
    df = df.dropna(subset=["user_id", "event"])
    df = df[df["value"] >= 0]  # domain constraint
    return df

def feature_engineer(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["hour"] = df["timestamp"].dt.hour
    df["day_of_week"] = df["timestamp"].dt.dayofweek
    df["is_weekend"] = df["day_of_week"] >= 5
    return df
```

**Version data:** `data/v1_raw/`, `data/v2_clean/`, `data/v3_features/`

### 5. Analysis / Modelling

**Statistical tests (choose correctly):**

| Question | Test | Assumptions |
|----------|------|-------------|
| Compare 2 means (paired) | Paired t-test / Wilcoxon | Normal / symmetric differences |
| Compare 2 means (independent) | t-test / Mann-Whitney | Normal / equal variance |
| Compare >2 means | ANOVA / Kruskal-Wallis | Normal / homoscedasticity |
| Proportions (2 groups) | Chi-square / Fisher's exact | Expected counts ≥ 5 |
| Correlation | Pearson / Spearman | Linear / monotonic |
| Regression | OLS / Poisson / Logistic | Linearity, independence, homoscedasticity |

**Modelling workflow:**
1. **Split:** Train/validation/test (temporal split for time series)
2. **Baseline:** Naive (mean/median, majority class) → benchmark
3. **Features:** Engineered, selected (permutation importance, SHAP)
4. **Model:** Start simple (linear, tree) → complex if justified
5. **Validate:** Cross-validation (stratified / time series split)
6. **Calibration:** Reliability diagrams, Brier score
7. **Uncertainty:** Prediction intervals, conformal prediction

**Report metrics with confidence intervals:**
```
Accuracy: 0.87 [0.84, 0.90] (95% CI, bootstrap n=1000)
F1: 0.82 [0.78, 0.86]
AUC: 0.91 [0.88, 0.93]
```

### 6. Visualization for Communication

**Principles:**
- Show the data (not just summaries)
- Uncertainty visible (error bars, ribbons, distributions)
- Accessible colours (colorblind-safe: viridis, tableau20)
- Label axes, units, sample sizes
- No chartjunk (3D, gratuitous gradients, pie charts)

**Tools:**
- Static: matplotlib, seaborn (publication quality)
- Interactive: plotly, altair (exploration, dashboards)
- Statistical: statsmodels graphics, arviz (Bayesian)

### 7. Experimentation (A/B Tests)

**Design:**
- Randomisation unit (user, session, request)
- Sample size calculation (power analysis)
- Guardrail metrics (don't harm revenue, latency, errors)
- Pre-registration (hypothesis, metrics, analysis plan)

**Analysis:**
- Intention-to-treat (all randomised)
- Per-protocol (actually exposed) as sensitivity
- Sequential testing (if peeking) → alpha spending
- Subgroup analysis (pre-specified only)

**Report:**
```
Experiment: <name>
Duration: <dates>
Sample: <N control, N variant>
Primary metric: <name>
Result: <estimate> [CI], p=<value>
Guardrails: <all passed/failed>
Conclusion: <reject/fail to reject H₀>
Recommendation: <ship / iterate / stop>
```

### 8. Reporting & Reproducibility

**Deliverable:** Jupyter Notebook (`.ipynb`) or Quarto/R Markdown with:
- [ ] All code cells runnable top-to-bottom
- [ ] Data hashes recorded
- [ ] Environment pinned (`requirements.txt` / `environment.yml` / `pixi.lock`)
- [ ] Random seeds set
- [ ] Figures saved as files (not just inline)
- [ ] Conclusions match statistics (no "trend toward significance")

**Export:** HTML + PDF + source notebook

**Save to memory:**
```bash
sigma memory put --layer knowledge --key "analysis:<name>" \
  --content "<notebook summary + key findings + limitations>" \
  --tags "analysis,<domain>"
```

## Rules

- **No p-hacking.** Pre-register or correct for multiple comparisons.
- **Correlation ≠ causation.** Say it every time.
- **Missing data is informative.** Don't just dropna() without analysis.
- **Outliers are data.** Investigate, don't auto-remove.
- **Model ≠ reality.** Report limitations, distribution shift risk.
- **Reproducibility > cleverness.** A boring reproducible analysis beats a clever one-time script.

## Failure modes

| Symptom | Cause | Action |
|---------|-------|--------|
| p < 0.05 but effect tiny | Overpowered / wrong metric | Report effect size + CI, not just p |
| Model works on test, fails prod | Data leakage / distribution shift | Check split, monitor drift |
| "Significant" but CI crosses 0 | Misinterpretation | Always report CI |
| Results change on re-run | No seed / non-determinism | Set seeds, pin versions |

## Verification

- Notebook runs top-to-bottom without errors
- Data hashes match recorded provenance
- All statistical tests have assumptions checked
- Effect sizes reported with confidence intervals
- Limitations section is honest and specific
- Evidence saved to memory with `analysis` tag

## Integration with SIGMA Runtime

The `data-scientist` role in the orchestrator uses this methodology.

```bash
sigma plan "Analyse user retention cohorts and identify churn predictors" --executor model
sigma run "Analyse user retention cohorts and identify churn predictors" --executor model
```
---
name: cbacablab-estimation-guide
description: Guides econometric and statistical estimation for CBA CAB Lab panel datasets, including clustered OLS for continuous/sensor outcomes, avoiding OLS on ordered Likert or binary outcomes, and running SurvivalScale with CBACABLab Likert helpers.
---

# CBA CAB Lab Estimation Guide

Use this guide when choosing, fitting, or interpreting statistical models for CBA CAB Lab survey and sensor datasets.

## 1. Accounting for Panel Structure, Clustering, and Incidental Parameters
- CBA CAB Lab panel datasets typically contain repeated observations per respondent (e.g., multiple questions per `respondent_id`).
- All estimation methods need to account for clusters (within-respondent correlation) in some way—for example, using cluster-robust standard errors (`cov_type="cluster"`, `cov_kwds={"groups": df["respondent_id"]}`) in `statsmodels` OLS, or using `block_id="block"` (where `block` maps to `respondent_id`) to perform a clustered bootstrap in `SurvivalScale`.
- All non-linear methods—including Tobit, probit, and logit—need to perform an incidental parameter correction when fixed effects/incidental parameters are present. In `SurvivalScale`, `parametric_bootstrap=True` is the built-in incidental parameter correction.
- Note when using within-respondent normalized predictors (such as `pupil_left_normalized`) vs. unstandardized/raw measures: normalization standardizes within each respondent (`mean ≈ 0`, `std = 1`), shifting interpretation to within-respondent standard-deviation units rather than raw physical/instrument units.

## 2. Continuous Outcomes: Clustered OLS and Boundary/Censoring Checks
- Ordinary Least Squares (`smf.ols`) is appropriate when the dependent variable is continuous/numeric (such as a continuous sensor measure or slider response).
- Include categorical controls using formula syntax such as `C(question)` when modeling question-level differences, and cluster standard errors by `respondent_id`.
- When running a panel with fixed effects, check the number of observations at the boundaries (censoring/corner limits): if observations at the boundaries are high, do not rely solely on OLS: run a Tobit model that accounts for both the clusters and the incidental parameters problem.
- Always check sample size, missingness, and model diagnostics alongside coefficient estimates and cluster-robust p-values/confidence intervals.

## 3. Likert Outcomes: Use `SurvivalScale` (Not OLS)
- Likert responses are ordered categories rather than cardinal intervals, so OLS should not be used when a Likert variable is the dependent variable.
- Check built-in Likert scales first with `ListLikertScales()` and `ListLikertScales(show_values=True)` (which includes scales such as `agree4`–`agree7`, `agree5_completely`, `happy7`, `helpful4`–`helpful7`, `numeric4`–`numeric7`, `quality5`, `quality7`, and `satisfied4`–`satisfied7_completely`), or pass a custom mapping dictionary in `LIKERT_SCALES`.
- Prepare Likert columns with `CBACABLab.AddLikertColumns(data, LIKERT_SCALES)`.
- Build the estimation DataFrame with `id`, `block` (set to `respondent_id`), `question`, predictor columns (`FEATURES`), and numeric `k` and `bound` columns, dropping missing values (`dropna()`).
- Run `from SurvivalScale import get_results` passing:
  - `data`: the prepared DataFrame (such as `analysis_data`)
  - `columns`: list of feature columns (defaults to all columns except `'k'`, `'question'`, and `'bound'` if `None`)
  - `bootstrap_iterations`: number of bootstrap iterations (default `1000`; use higher values such as `1000` for final inference)
  - `alpha`: significance level for bootstrap confidence intervals (default `0.05`)
  - `block_id`: column name used for blocking/clustering in the bootstrap analysis (e.g., `block_id="block"` for clustered bootstrap)
  - `parametric_bootstrap`: boolean (`default False`) controlling the parametric bootstrap incidental parameter correction
  - `test_cj_difference`: boolean (`default False`) controlling whether to test for differences in `Cj` values across questions
- Inspect the three returned DataFrames: `cj` (question-level `Cj` values), `beta` (variable-level `beta` values, marginal/discrete effects, and confidence bounds), and `metrics` (overall model fit metrics including McFadden pseudo R-squared, log-likelihood, AIC, BIC, etc.).
- **Separate packages:** `SurvivalScale` is an independent package, not part of `CBACABLab`, and installing `CBACABLab` does not install it. Check whether it is available in the active environment; if not, ask the user before installing it with `python -m pip install SurvivalScale`. Import estimation with `from SurvivalScale import get_results`. Use `CBACABLab.ListLikertScales` and `CBACABLab.AddLikertColumns` only for data preparation. Do not describe SurvivalScale as a CBACABLab module or helper.
- For questions about `SurvivalScale` methodology contact its developers (Ben Smith, Sona Klucarova, and Jadrian Wooten) and the repository (`https://github.com/tazzben/Likert-estimation`) and reference the papers in its README.
- **Alternative (Ordered Logit / Ordered Probit):** Ordered logit or ordered probit are alternatives, though they typically require more data than is common in laboratory experiments. If using panel data with fixed effects, the workflow must still address **clustering** and the **incidental parameters problem**.

## 4. Guardrails Against Mis-specified Models
- **Likert dependent variables:** Strongly flag and steer away from OLS on ordered Likert outcomes; use `SurvivalScale` instead.
- **Binary dependent variables:** Flag OLS (linear probability models) when the outcome is binary, as predicted values are not bounded to `[0, 1]` and variance is heteroskedastic; recommend logit/probit models with clustering/panel adjustments and incidental parameter correction instead.
- **Censored/bounded continuous outcomes:** Flag OLS when boundary observations are high in a fixed-effects panel; use a Tobit model addressing both clustering and the incidental parameters problem.

## 5. Guardrails for Chatbot Guidance
* State why a model fits or fails (scale type, boundary concentration, sample size, clustering, incidental parameters) before generating estimation code.
* Prefer writing clear, inspectable notebook steps so the researcher sees data checks and model specifications explicitly.

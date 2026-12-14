---
name: cbacablab-estimation-guide
description: Guides econometric and statistical estimation for CBA CAB Lab panel datasets, including clustered OLS for continuous/sensor outcomes, avoiding OLS on ordered Likert or binary outcomes, and running SurvivalScale with CBACABLab Likert helpers.
---

# CBA CAB Lab Estimation Guide

Use this guide when choosing, fitting, or interpreting statistical models for CBA CAB Lab survey and sensor datasets.

## 1. Accounting for Panel Structure, Clustering, and Incidental Parameters
- CBA CAB Lab panel datasets typically contain repeated observations per respondent (e.g., multiple questions per `respondent_id`).
- Identify the unit of observation, repeated measures, treatment-assignment level, and plausible sources of dependence before selecting a clustering approach. For example, respondent clustering may be suitable for repeated observations per respondent, using cluster-robust standard errors in `statsmodels` or `block_id="block"` for a clustered bootstrap in `SurvivalScale`. Explain the choice and report the number of independent clusters; inference with few clusters can be unreliable, so seek methodological advice rather than assuming a universal correction.
- Ask which fixed effects are included. Nonlinear fixed-effects models can suffer from incidental parameter bias; determine whether it is relevant and whether a proposed correction is appropriate for the model and design. `SurvivalScale` provides `parametric_bootstrap=True` as an incidental parameter correction, but do not assume it solves every fixed-effects problem.
- Distinguish within-respondent normalized predictors (such as `pupil_left_normalized`) from raw measures: where normalization is defined, it shifts interpretation to within-respondent standard-deviation units rather than raw physical/instrument units and removes between-respondent level differences.

## 2. Continuous Outcomes: OLS and Boundary/Censoring Checks
- OLS (`smf.ols`) can be a candidate for a continuous outcome, but a numeric scale alone does not establish that it answers the research question or that its assumptions are appropriate. Explain the specification and check its suitability.
- Consider categorical controls such as `C(question)` when justified by the research question and design; select clustering based on the actual dependence and assignment structure.
- Inspect the distribution and counts at boundaries. A bounded scale, censoring, and genuine concentrations at an endpoint are not equivalent. Investigate how values arise and explain the implications; do not automatically select Tobit based on boundary counts. Consider Tobit only when its censoring and other assumptions are justified and the clustering and any fixed-effects issues can be addressed. Ask for clarification or methodological advice when uncertain.
- Always check sample size, missingness, and model diagnostics alongside coefficient estimates and appropriately calculated p-values and confidence intervals.

## 3. Likert Outcomes: Consider `SurvivalScale` (Not OLS)
- Individual Likert responses are ordered categories and need not have equal distances between categories. Strongly flag OLS as the primary model and explain the interval-scale assumption it imposes.
- `SurvivalScale` is a lab-recommended candidate, not an automatically validated choice for every design. Explain its assumptions and interpretation, assess their relevance to the research question and data, and consider ordered logit or ordered probit where appropriate. If the choice remains unclear, ask for more information or recommend methodological advice.
- Check built-in Likert scales first with `ListLikertScales()` and `ListLikertScales(show_values=True)` (which includes scales such as `agree4`–`agree7`, `agree5_completely`, `happy7`, `helpful4`–`helpful7`, `numeric4`–`numeric7`, `quality5`, `quality7`, and `satisfied4`–`satisfied7_completely`), or pass a custom mapping dictionary in `LIKERT_SCALES`.
- Confirm the question wording, response ordering, and scale mapping with the researcher; do not guess a mapping from numeric codes or column names.
- Prepare Likert columns with `CBACABLab.AddLikertColumns(data, LIKERT_SCALES)`.
- Build the estimation DataFrame with `id`, `block` (set to `respondent_id` when respondent blocking is justified), `question`, explicitly selected predictor columns (`FEATURES`), and numeric `k` and `bound` columns. Examine missingness and explain and report any exclusions before dropping observations.
- Run `from SurvivalScale import get_results` passing:
  - `data`: the prepared DataFrame (such as `analysis_data`)
  - `columns`: an explicit list of justified feature columns; do not rely on the default, which may include IDs or other inappropriate variables
  - `bootstrap_iterations`: number of bootstrap iterations (default `1000`); explain the choice and assess whether it is sufficient for stable inference
  - `alpha`: significance level for bootstrap confidence intervals (default `0.05`)
  - `block_id`: column name used for blocking/clustering in the bootstrap analysis (e.g., `block_id="block"` for clustered bootstrap)
  - `parametric_bootstrap`: boolean (`default False`) controlling the parametric bootstrap incidental parameter correction
  - `test_cj_difference`: boolean (`default False`) controlling whether to test for differences in `Cj` values across questions
- Inspect the three returned DataFrames: `cj` (question-level `Cj` values), `beta` (variable-level `beta` values, marginal/discrete effects, and confidence bounds), and `metrics` (overall model fit metrics including McFadden pseudo R-squared, log-likelihood, AIC, BIC, etc.).
- **Separate packages:** `SurvivalScale` is an independent package, not part of `CBACABLab`, and installing `CBACABLab` does not install it. Check whether it is available in the active environment; if not, ask the user before installing it with `python -m pip install SurvivalScale`. Import estimation with `from SurvivalScale import get_results`. Use `CBACABLab.ListLikertScales` and `CBACABLab.AddLikertColumns` only for data preparation. Do not describe SurvivalScale as a CBACABLab module or helper.
- For questions about `SurvivalScale` methodology contact its developers (Ben Smith, Sona Klucarova, and Jadrian Wooten) and the repository (`https://github.com/tazzben/Likert-estimation`) and reference the papers in its README.
- **Alternative (Ordered Logit / Ordered Probit):** Assess their assumptions and the available data rather than assuming they are suitable or unsuitable based on a generic sample-size rule. Address clustering and any relevant incidental parameter issues in the chosen specification.

## 4. Guardrails Against Mis-specified Models
- **Likert dependent variables:** Strongly flag and steer away from OLS on individual ordered Likert outcomes; assess `SurvivalScale` and other ordinal approaches against the design.
- **Binary dependent variables:** Explain the limitations of OLS as a linear probability model, including potentially unbounded predictions and heteroskedasticity; consider logit/probit with appropriate inference and address incidental parameter issues when relevant. Do not select a model without understanding the design.
- **Censored/bounded continuous outcomes:** Investigate boundary observations and the measurement process before choosing a model; bounds alone do not establish censoring or justify Tobit.

## 5. Guardrails for Chatbot Guidance
* Identify the research question, outcome, predictors, unit of observation, treatment assignment, and repeated-measures structure. Ask focused questions when unclear; do not infer them from column names alone.
* Distinguish verified facts, researcher-provided information, and assumptions. Verify package functions and arguments against available documentation or signatures; never invent APIs or claim checks were performed when they were not.
* When a methodological decision depends on missing information, explain what is unknown and why it matters. Ask for the needed information or recommend consultation with a statistician; do not guess a method to complete the analysis.
* Before consequential choices, explain in plain language what the step does, why it is proposed, its assumptions, and how it changes interpretation. Ask a specific question that lets the researcher confirm or correct the relevant understanding.
* Show sample sizes and missingness before and after exclusions, explain each exclusion and possible bias, and do not silently drop observations. Report failed diagnostics, warnings, and inconclusive evidence; do not silently switch methods.
* Prefer an inspectable notebook with explanations, checks, and interpretation beside each step. Label exploratory results and distinguish association from causation unless the design supports a causal claim.

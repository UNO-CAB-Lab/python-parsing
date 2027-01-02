---
name: cbacablab-exploratory-and-sensor-prep
description: Guides exploratory data analysis, sensor/survey loading, within-respondent normalization, summary statistics, KDE plots, and LOESS plots for CBA CAB Lab datasets using CBACABLab. Use when preparing or exploring iMotions sensor and Qualtrics survey data prior to estimation.
---

# CBA CAB Lab Exploratory and Sensor Preparation

Use this guide when loading, inspecting, normalizing, or plotting CBA CAB Lab sensor and survey datasets before statistical estimation.

## 1. Loading Survey and Sensor Data into the Database
- Study folders typically contain `Survey.xlsx`, `Survey.csv`, and a `sensorData` directory, with a local SQLite/database file (`data.db`) created to store parsed data.
- Use `AutoDetermineQuestionIdtoQuestionNameMapping` to map Qualtrics QIDs to question names.
- Use `LoadSurveyData` (`databaseName`, `surveyName`) to load survey data (typically a one-time setup per database).
- Use `LoadSensorData` (`databaseName`, `sensorFolder`, `boundedboxes`, `tag`, `rebuild`, `questionIdtoQuestionName`, `agg`) to load iMotions sensor measures:
  - Screen regions can be defined as pixel bounding boxes `(left, right, top, bottom)` under a `tag` (such as `"left"` or `"right"`), or `boundedboxes=None` if region filtering is not needed.
  - `rebuild=True` clears existing sensor data before loading.
  - Supported `agg` methods include `mean`, `median`, `sum`, `min`, `max`, `std`, and `var`.
- Inspect available questions and sensor columns before building tables using `ListQuestions(databaseName)` and `ListInstrumentColumns(databaseName=databaseName)`.

## 2. Building Analysis Tables and Normalizing Sensor Measures
- Use `CreatePanelData` (`question_level_columns`, `respondent_level_columns`, `tagFilter`, `instrumentProperties`, `databaseName`) to build a respondent-by-question panel table combining survey responses and sensor measures.
- Other table loaders include `LoadQuestionsWide` (survey-only wide by respondent), `LoadSurveyWithSensorDataWide` (one row per respondent and question), and `LoadSurveyWithSensorDataLong` (long format with `tag`, `property`, and `value` fields).
- Decide whether within-respondent normalization fits the research question before using `normalizeSensorDataByRespondent`. Explain that it compares values to each respondent's own baseline and variability, changes units to within-person standard deviations, and removes between-person level differences. Ask the researcher whether the within-person comparison is intended.
- Before normalizing, check for respondents with too few non-missing observations or zero variation; explain where normalization is undefined and agree on how to handle affected observations. Where it is defined, verify centering and scaling with `returnDescriptiveStatsByRespondent`.
- Check missing values (`NaN`s) and tag coverage (for example, `pupil_right` or `duration_right` may be missing when gaze or data is absent). Report sample sizes and missingness before and after exclusions, explain why observations are excluded and potential bias, and do not silently drop them when plotting or modeling.

## 3. Exploratory Summaries and Plots
- **Summary statistics:** Use `SummaryStatisticsOfCounts` for categorical columns (such as `response`) and `SummaryStatisticsOfContinuous` for numeric columns (optionally passing `save=...` to export CSVs).
- **KDE plots:** Use `ProjectKDEPlot` on non-null series (`[df[col].dropna() for col in ...]`) with `label`, `labels`, and `mean=True` to compare distributions across tags or raw vs. normalized measures. Always inspect function signatures/docstrings if passing optional arguments.
- **LOESS plots:** Use `CreateLOESSPlots` (single `ycolumn` across multiple `bandwidths`) and `CreateMultipleLOESSPlots` (multiple `ycolumns` across `bandwidths`) with `xcolumn`, `xlabel`, `ylabel`, `title`, `xStep`, and optional `save=...` to inspect non-linear relationships without assuming linearity. Smaller bandwidths follow local variation more closely; larger bandwidths produce smoother curves.

## 4. Handoff to Estimation
- Before moving to estimation, confirm variable types, whether a variable is raw vs. within-respondent normalized, respondent/cluster IDs (`respondent_id`), and whether the outcome is continuous, bounded/censored, binary, or ordered Likert.

## 5. Protecting Respondent Data
- Anything the assistant reads, including files, notebook output, and tool results, may be sent to its model provider. Do not open raw survey or sensor files, or print or read respondent-level rows, unless the researcher confirms that sharing them with this assistant is authorized.
- Prefer shapes, column names, and missingness counts. Summaries and plots can still identify people when groups are small, so check with the researcher before reading them.

## 6. Researcher Understanding and Uncertainty
- Identify the research question, outcome, predictors, unit of observation, and repeated-measures structure; ask focused questions when unclear instead of guessing from column names.
- Separate verified facts, researcher-provided information, and assumptions. Check package functions and arguments against available documentation or signatures; do not invent APIs or claim unperformed checks.
- If an important choice depends on missing information, explain what is unknown and why it matters. Ask for clarification or recommend methodological advice rather than guessing.
- Before consequential steps, explain in plain language what they do, why they are proposed, their assumptions, and their effect on interpretation. Ask a specific question that lets the researcher confirm or correct the relevant understanding.
- Prefer an inspectable notebook with explanations, checks, and interpretation beside each step. Label exploratory results and distinguish association from causation unless the design supports a causal claim. Report failed checks, warnings, or inconclusive evidence rather than silently changing the analysis.

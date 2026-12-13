---
name: cbacablab-exploratory-and-sensor-prep
description: Guides exploratory data analysis, sensor/survey loading, within-respondent normalization, summary statistics, KDE plots, and LOESS plots for CBA CAB Lab datasets using CBACABLab. Use when preparing or exploring iMotions sensor and Qualtrics survey data prior to estimation.
---

# CBA CAB Lab Exploratory and Sensor Preparation

Use this guide when loading, inspecting, normalizing, or plotting CBA CAB Lab sensor and survey datasets before statistical estimation.

## 1. Loading Survey and Sensor Data into the Database
- Study folders typically contain `Survey.xlsx`, `Survey.csv`, and a `sensorData` directory, with a local SQLite/database file (`data.db`) created to store parsed data.
- Use `AutoDetermineQuestionIdToQuestionNameMapping` to map Qualtrics QIDs to question names.
- Use `LoadSurveyData` (`databaseName`, `surveyName`) to load survey data (typically a one-time setup per database).
- Use `LoadSensorData` (`databaseName`, `sensorFolder`, `boundedboxes`, `tag`, `rebuild`, `questionIdToQuestionName`, `agg`) to load iMotions sensor measures:
  - Screen regions can be defined as pixel bounding boxes `(left, right, top, bottom)` under a `tag` (such as `"left"` or `"right"`), or `boundedboxes=None` if region filtering is not needed.
  - `rebuild=True` clears existing sensor data before loading.
  - Supported `agg` methods include `mean`, `median`, `sum`, `min`, `max`, `std`, and `var`.
- Inspect available questions and sensor columns before building tables using `ListQuestions(databaseName)` and `ListInstrumentColumns(databaseName=databaseName)`.

## 2. Building Analysis Tables and Normalizing Sensor Measures
- Use `CreatePanelData` (`question_level_columns`, `respondent_level_columns`, `tagFilter`, `instrumentProperties`, `databaseName`) to build a respondent-by-question panel table combining survey responses and sensor measures.
- Other table loaders include `LoadQuestionsWide` (survey-only wide by respondent), `LoadSurveyWithSensorDataWide` (one row per respondent and question), and `LoadSurveyWithSensorDataLong` (long format with `tag`, `property`, and `value` fields).
- Because respondents have different baseline ranges and variability across sensor metrics, use `normalizeSensorDataByRespondent` to center each respondent's sensor values around zero with a standard deviation of `1.0`.
- Verify per-respondent centering and scaling using `returnDescriptiveStatsByRespondent`.
- Check for missing values (`NaN`s) and tag coverage (for example, `pupil_right` or `duration_right` may have missing values when gaze or data is absent for a tag/question), and drop missing values explicitly when plotting or modeling.

## 3. Exploratory Summaries and Plots
- **Summary statistics:** Use `SummaryStatisticsOfCounts` for categorical columns (such as `response`) and `SummaryStatisticsOfContinuous` for numeric columns (optionally passing `save=...` to export CSVs).
- **KDE plots:** Use `ProjectKDEPlot` on non-null series (`[df[col].dropna() for col in ...]`) with `label`, `labels`, and `mean=True` to compare distributions across tags or raw vs. normalized measures. Always inspect function signatures/docstrings if passing optional arguments.
- **LOESS plots:** Use `CreateLOESSPlots` (single `ycolumn` across multiple `bandwidths`) and `CreateMultipleLOESSPlots` (multiple `ycolumns` across `bandwidths`) with `xcolumn`, `xlabel`, `ylabel`, `title`, `xStep`, and optional `save=...` to inspect non-linear relationships without assuming linearity. Smaller bandwidths follow local variation more closely; larger bandwidths produce smoother curves.

## 4. Handoff to Estimation
- Before moving to estimation, confirm variable types, whether a variable is raw vs. within-respondent normalized, respondent/cluster IDs (`respondent_id`), and whether the outcome is continuous, bounded/censored, binary, or ordered Likert.

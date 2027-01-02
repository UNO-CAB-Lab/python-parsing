---
name: cbacablab-panel-workflow
description: Guides agentic workflows for UNO-CAB-Lab/python-parsing to prepare survey and iMotions sensor data and export analysis-ready panel CSVs. Prefers generating a clear, step-by-step analysis notebook so researchers can inspect each step, using MCP tools only when running automated or unattended pipelines.
---

# CBACABLab Panel Workflow

Use this skill when working with `UNO-CAB-Lab/python-parsing` study directories containing Qualtrics survey exports and iMotions sensor data.

By default, **prefer creating or updating an analysis notebook** (such as `cbacablab_panel_workflow.ipynb`) with clear, sequential cells so the researcher sees every step, intermediate check, and parameter choice. Only invoke `CBACABLab` MCP tools when the user explicitly asks for automation, batch/unattended execution, or direct tool-driven runs without notebook steps.

## Expected Study Inputs

Before writing notebook cells or running pipeline steps, check the target `project_dir` (and verify file paths):

* **Qualtrics Excel export:** Typically `Survey.xlsx` in `project_dir`.
* **Qualtrics CSV export:** Typically `Survey.csv` in `project_dir`, exported from Qualtrics with **internal IDs in the header** (`QID...`) so question IDs map cleanly to question names.
* **iMotions sensor files:** Typically a `sensorData/` folder (or custom sensor directory path) inside `project_dir`.
* **SQLite database:** Defaults to `data.db` inside `project_dir` (or a custom database filename).
* **Panel output CSV:** Defaults to `panel.csv` inside `project_dir` (or a custom CSV filename).

## Default Workflow: Step-by-Step Analysis Notebook

When the user wants to build a database, inspect columns, or create a panel dataset interactively or transparently:

1. **Setup and path verification cell:** Set `project_dir`, confirm `Survey.xlsx`, `Survey.csv`, and the sensor folder exist, and import `CBACABLab`.
2. **Question mapping cell:** Map Qualtrics QIDs to question names from `Survey.xlsx` and `Survey.csv`, and print a sample/summary so the user can verify the mapping before loading sensor data.
3. **Database loading cell:** Load survey data and iMotions sensor data into the SQLite database (`data.db`), clearly showing whether `rebuild=True` is set and displaying table/row counts or loaded columns.
4. **Column inspection cell:** List available survey questions and sensor instrument columns from the database so the user can verify exact column names (`question_level_columns`, `respondent_level_columns`, `instrument_properties`, `tagFilter`).
5. **Panel export cell:** Generate the panel DataFrame, save it to CSV (for example, `panel.csv`), and print shape, column names, and missingness counts. Do not add a row preview (`head()`) by default; the researcher can open the CSV or add a preview themselves. See the guardrails below on respondent-level data.

Do not collapse an interactive workflow into a single opaque command when the user benefits from seeing each stage in a notebook.

## Automation Exception: Using MCP Tools

Use the `CBACABLab` MCP tools (`build_database_and_create_panel`, `create_panel_data`, `list_questions`, `list_instrument_columns`, `auto_determine_question_mapping`, `load_survey_data`, `load_sensor_data`) **only when used for automation**—such as:

* Automated or scripted multi-run / batch workflows requested by the user.
* Quick non-interactive checks or re-exports where the user asks to automate execution directly rather than build or inspect a notebook.

When using MCP tools for automation:
* Prefer `create_panel_data` over `build_database_and_create_panel` when `data.db` already exists and only column selections, tags, or output CSV names change.
* Inspect existing questions and instrument columns (`list_questions`, `list_instrument_columns`) before filtering columns when unsure of exact names.

## Operational Guardrails

* **Keep all processing local:** Never upload or transmit raw survey or biometric sensor files outside the local environment.
* **Protect respondent-level data:** Anything the assistant reads, including processed files, notebook output, and MCP tool results, may be sent to its model provider even though processing is local. Do not open `Survey.csv`, `Survey.xlsx`, sensor files, `data.db`, or panel CSVs to read rows, and do not print or read row previews, unless the user confirms that sharing them with this assistant is authorized. Survey exports can contain names, email addresses, IP addresses, and locations.
* **Leave MCP row previews off:** MCP panel tools return paths, row counts, and column names by default. Do not enable `CBACABLAB_MCP_PREVIEW` yourself; that decision belongs to the researcher.
* **Check before overwriting:** Rebuilding `data.db` or overwriting an existing notebook or panel CSV alters files on disk—confirm with the user before overwriting existing files unless they explicitly asked to replace them.
* **Report clear summaries:** After creating a notebook or running an automated pipeline step, report the resolved paths, key parameters used, and output summary (row count, columns, or cell structure).

## Researcher Understanding and Uncertainty

* Identify the research question, relevant variables, unit of observation, and repeated-measures structure; ask focused questions when unclear instead of guessing from column names or mappings.
* Separate verified facts, researcher-provided information, and assumptions. Verify package functions and arguments against available documentation or signatures; do not invent APIs or claim unperformed checks.
* When a consequential choice depends on missing information, explain what is unknown and why it matters. Ask for clarification or recommend methodological advice rather than guessing.
* Explain in plain language what each consequential step does, why it is proposed, its assumptions, and how it affects the resulting data or interpretation. Ask a specific question that lets the researcher confirm or correct the relevant understanding.
* Show row and respondent counts and missingness before and after exclusions or filtering, explain the reasons and potential bias, and do not silently drop observations. Report failed checks, warnings, and inconclusive evidence rather than silently changing the workflow.
* In notebooks, put explanations and checks beside each step. Label exploratory findings and distinguish associations from causal conclusions unless the study design supports causality.

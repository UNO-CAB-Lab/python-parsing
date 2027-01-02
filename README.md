# CBA CAB Lab 

This module is part of the UNO's CBA CAB Lab project to expand the labs usage to everyone interested in using it. It provides a set of tools that automatically map question data from Qualtrics to the data that is generated through instruments (iMotions). In this process, it generates a SQLite database that can be used directly.  However, it also contains numerous helpful functions for selecting and filtering the data you want for analysis. This project is managed by Ben Smith, so please reach out to him if you have any questions.

## How do I install this module?

To install this module, you can use pip:
```
python -m pip install CBACABLab
```

To install this module with conda, you can use the following command:

```
conda install -c tazzben -c conda-forge CBACABLab
```

If you don't yet have Python installed, we recommend installing Anaconda, which is a open-source distribution of Python that includes useful packages for data analysis. You can download Anaconda from [here](https://www.anaconda.com/products/distribution). We also recommend you install Microsoft [Visual Studio Code](https://code.visualstudio.com/) to work with notebook files.

The recommended way to use this module is the `Analysis.ipynb` notebook, included in this repository and with lab-provided data. It walks through loading, filtering, and exporting data. See [Start Here](START_HERE.md) for a short study-folder guide.

## Preparing a Qualtrics Study for iMotions

For a **CBA CAB Lab study**, researchers should provide their lab collaborator access to the Qualtrics survey. CBA CAB Lab staff will add the embedded data fields and question JavaScript before data collection.

The following instructions are for CBA CAB Lab staff and other labs setting up their own studies. Complete them **before collecting data**. CBACABLab uses the resulting identifiers and markers to link survey responses to sensor measurements and assign measurements to questions.

1. **Add embedded data fields in Qualtrics.** In Survey Flow, add an Embedded Data element before the survey blocks with the exact field names `iMotionsStudy` and `iMotionsRespondent`. In the lab's setup, their values come from the panel or URL; creating the fields alone does not populate them. Configure your iMotions/Qualtrics integration to supply the values and verify them in a test export.
   - `iMotionsStudy` identifies the iMotions study. The current CBACABLab loader matches records using respondent ID, not study ID; do not combine studies with overlapping respondent IDs in the same database.
   - `iMotionsRespondent` identifies the respondent. CBACABLab reads this field as a numeric respondent ID and matches it to the numeric second part of an iMotions sensor CSV filename, such as `001_00010.csv` for respondent `10`. Rows without a numeric ID are ignored; IDs `99` and `999` are excluded by the current loader.
2. **Add question markers.** For every survey question, open its JavaScript editor in Qualtrics and add the code in [`qualtrics_script/standard_question.js`](qualtrics_script/standard_question.js). Preserve any existing question-specific JavaScript and check for conflicts instead of blindly overwriting it. The script sends the question's Qualtrics ID as a start marker when the question is ready, and the same ID with `_end` appended as an end marker when the page unloads. CBACABLab uses the paired markers to identify the question's sensor-data window.
   - Use one question per page with this script. It stores the current question ID in a shared `window` variable, so multiple questions on the same page can produce incorrect end markers.
3. **Run an end-to-end test before collecting participants.** Run the survey through the actual iMotions setup, export a test survey and sensor file, and confirm that both embedded fields are populated and that the survey respondent ID matches the sensor filename. Check the sensor file's `MarkerName` and `Timestamp` columns for the expected question IDs and corresponding `_end` markers in the correct order, including the final question. Confirm that CBACABLab maps and loads the intended questions and produces sensor data for them. Use the iMotions id of 99 to test as it is automatically excluded from the database. If you are using your own data, confirm that the survey exports and iMotions files have the expected formats and adjust the paths and settings accordingly.
4. **Send collected survey files and sensor files to the researcher after 10 observations.** This allows the researcher to confirm that the survey and sensor data are being collected correctly before continuing with the study.

For question mapping, export both `Survey.xlsx` and `Survey.csv`, with **Use internal IDs in header** enabled for the CSV. Missing or incorrect identifiers or markers can prevent matching or leave question-level sensor data missing; resolve test failures before collecting study data.

## Using the Notebook Provided by CBA CAB Lab

1. Open your study folder in VS Code. A lab-provided folder contains `Survey.xlsx`, `Survey.csv`, `sensorData`, and the analysis notebook.
2. Install CBACABLab as described above, then open the notebook and select the Python kernel for the same environment. The notebook's SurvivalScale example requires the separately installed `SurvivalScale` package.
3. In the notebook settings, set `STUDY_DIR` to your study folder. Its default, `.`, is the kernel's current working directory, which may differ from the notebook's folder. The loaders also accept absolute or relative paths and `Path` objects, and expand `~` to the home directory.
4. Review the cells before running them in order, updating example question names and settings for your study. Some cells rebuild sensor data in the database; check their settings before running them. Review intermediate checks and outputs, and do not assume the example models are appropriate for your research question.

If you are using your own data, first confirm that the survey exports and iMotions files match the expected formats and update the notebook paths and settings as needed. MCP is optional and is not required for the notebook workflow.

## Methods Provided by CBACABLab

The following methods are provided by `CBACABLab`:

* `LoadSurveyData` loads Qualtrics survey responses into a SQLite database.
* `LoadSensorData` loads iMotions sensor and instrument data from CSV files into a SQLite database.
* `AutoDetermineQuestionIdtoQuestionNameMapping` creates a mapping between Qualtrics question IDs and question names.
* `ListQuestions` returns the distinct survey questions stored in the database.
* `LoadQuestionsWide` returns survey responses with one respondent per row and each question as a column.
* `LoadSurveyWithSensorDataLong` combines survey, sensor, and instrument data in long format.
* `LoadSurveyWithSensorDataWide` combines survey, sensor, and instrument data in wide format.
* `ListInstrumentColumns` returns the distinct instrument properties stored in the database.
* `ListLikertScales` returns the Likert scales available in the settings.
* `normalizeSensorDataByRespondent` normalizes each respondent's sensor columns to a mean of zero and a standard deviation of one.
* `returnDescriptiveStatsByRespondent` calculates descriptive sensor statistics for each respondent.
* `LikertToK` converts Likert responses to 0-based numeric values using a selected scale.
* `AddLikertColumns` adds numeric `k` and scale-bound `bound` columns to a panel dataset.
* `CreatePanelData` merges question-level and respondent-level data into a single panel dataset.
* `SummaryStatisticsOfCounts` displays count and percentage distributions for categorical columns.
* `SummaryStatisticsOfContinuous` displays descriptive statistics for continuous numeric columns.
* `ProjectKDEPlot` plots kernel density estimates for one or more data series.
* `CreateLOESSPlots` plots LOESS curves for a response variable at specified bandwidths.
* `CreateMultipleLinePlots` plots several response columns against a shared x-axis variable.
* `CreateMultipleLOESSPlots` plots LOESS curves for several response columns and bandwidths.
* `makeHeatMap` creates a heatmap with one data frame controlling the colors and another supplying annotations.

Every method has a docstring that describes its purpose, parameters, and return values. You can access the docstring by using the `help()` function in Python. For example, to see the docstring for the `LoadSurveyData` method, you can run:

```python
from CBACABLab import LoadSurveyData
help(LoadSurveyData)
```

This information is also available when typing in the method name within Visual Studio code.

## Using the AI Skills

Lab-provided study folders may include CBACABLab AI skills. They help compatible assistants explain preparation and analysis choices, ask for missing information, and flag potential modeling problems.

**Installing CBACABLab does not automatically install the skills.** Skill locations and discovery depend on the AI client and its configuration. Open the study folder as your workspace and check your client's skill list before relying on them. In VS Code, use **Chat: Open Customizations** and inspect **Skills**; see the [VS Code skill-location reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) for supported locations. The `.agents/skills` directory in this repository is not necessarily discovered by every client or harness.

After confirming discovery, you could ask:

> Use the CBACABLab skills to help me understand my study data. Explain important choices and ask me when information is missing.

Skills are guidance, not a guarantee of correct analysis. Review the notebook and consult a qualified methods expert when needed. See the privacy guidance below before using an AI assistant with study data.



## Using CBACABLab with AI Assistants (MCP) (Experimental and not recommended for production use)

`CBACABLab` includes a built-in **Model Context Protocol (MCP)** server so you can parse Qualtrics and iMotions files, inspect available variables, and export panel datasets using natural language in **Visual Studio Code** or **Claude Desktop**—without writing Python scripts or notebooks.  This is not the recommended way to use `CBACABLab` but might make sense in automation pipelines.  Moreover, the use of the package is not as customizable as writing your own scripts or notebooks, so we recommend using the notebook for most use cases.

CBACABLab and its MCP server process files locally. However, an AI client may send prompts, selected file contents, tool results, or notebook output to its model provider. Before using an assistant with study data, review your client's settings, institutional policies, and participant-consent requirements. Do not share sensitive data unless authorized.

**What stays local and what may be shared**

* The server runs on your own computer, including when you start it with `uvx`. `uvx` downloads the package from PyPI, as `pip` does; it does not upload study data.
* The panel tools return file paths, row counts, column names, and question mappings to the assistant, not respondent rows. **Versions 0.1.2 and earlier always return the first five rows of the panel**, which can include survey answers, demographics, and sensor measurements, so use a newer version with sensitive data.
* An assistant with access to your files can still open `Survey.csv`, `data.db`, or `panel.csv` directly. Survey exports can contain names, email addresses, IP addresses, and locations. For sensitive studies, use the notebook without an AI assistant, or use a model approved by your institution.

### 1. Install uv

Install [uv](https://docs.astral.sh/uv/getting-started/installation/). You do not need to install Python or CBACABLab separately for the MCP server: `uvx`, which is included with uv, downloads what it needs the first time the server starts. (The notebook still requires the normal `pip` or `conda` installation.)

If you would rather use an existing Python or Conda environment, see [Using an Existing Python Environment](#using-an-existing-python-environment).

---

### 2. Configure Visual Studio Code

1. Open your study folder in VS Code.
2. Create a file named `.vscode/mcp.json` in that folder (or run **MCP: Open User Configuration** from the Command Palette `Ctrl+Shift+P` / `Cmd+Shift+P` to enable it globally).
3. Add the following configuration:

```json
{
  "servers": {
    "cbacablab": {
      "command": "uvx",
      "args": ["--python", "3.12", "--from", "CBACABLab", "cbacablab-mcp"]
    }
  }
}
```

---

### 3. Configure Claude Desktop

1. Open Claude Desktop and go to **Settings > Developer > Edit Config** to open `claude_desktop_config.json`:
   * **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
   * **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
2. Add the `cbacablab` server entry:

```json
{
  "mcpServers": {
    "cbacablab": {
      "command": "uvx",
      "args": ["--python", "3.12", "--from", "CBACABLab", "cbacablab-mcp"]
    }
  }
}
```

3. Restart Claude Desktop.

---

### Configuration Options

* **If the client cannot find `uvx`:** replace `"uvx"` with its full path, which you can find with `which uvx` (macOS / Linux) or `where uvx` (Windows). On Windows, use double backslashes in JSON paths.
* **Using a fixed version:** replace `"CBACABLab"` in `args` with a specific release, in the form `"CBACABLab==X.Y.Z"`, to keep a study on the same version.
* **Updating:** `uvx` reuses the version it has already downloaded. Run `uvx --refresh --python 3.12 --from CBACABLab python -c "import CBACABLab"` to fetch the latest release, then restart the server.
* **Row previews (off by default):** to let the panel tools return the first five panel rows to the assistant, add `"env": {"CBACABLAB_MCP_PREVIEW": "1"}` to the `cbacablab` entry. Only do this if you are authorized to share respondent-level data with your AI provider.

#### Using an Existing Python Environment

Install CBACABLab with `pip` or `conda` as described in [How do I install this module?](#how-do-i-install-this-module), activate that environment, and find its Python path with `which python` (macOS / Linux) or `where python` (Windows). Then use these values in the configuration above:

```json
"command": "/path/to/python",
"args": ["-m", "CBACABLab.mcp_server"]
```

---

### 4. Example Prompts & Available Tools

Assuming your study folder contains `Survey.xlsx`, `Survey.csv` (exported from Qualtrics with *Use internal IDs in header* checked), and your `sensorData/` directory, you can ask your AI assistant:

* **Build the database and export a panel CSV from scratch:**
  > *"Using CBACABLab on `/path/to/study_folder`, build the SQLite database from `Survey.xlsx`, `Survey.csv`, and `sensorData/`, and export `panel.csv` with question-level columns `Q1, Q2, Q3`, respondent-level columns `Q4_4, Q5_4, Q6, Q7`, and instrument properties `Attention, Joy`."*
* **Inspect variables in an existing database:**
  > *"List all available survey questions and sensor instrument columns in `data.db` inside `/path/to/study_folder`."*
* **Export a new panel CSV without re-parsing raw sensor files:**
  > *"From the existing `data.db` in `/path/to/study_folder`, create `panel_emotions.csv` using `Q1, Q2` as question-level columns, `Q6, Q7` as respondent-level columns, and `Joy, Saccade Amplitude, Engagement` as instrument properties."*

#### Exposed MCP Tools

| Tool | Purpose |
| :--- | :--- |
| `build_database_and_create_panel` | End-to-end pipeline: maps question IDs, loads survey and sensor files (rebuilding `data.db`), and exports `panel.csv`. |
| `create_panel_data` | Generates a panel CSV from an existing `data.db` without re-parsing raw sensor files. |
| `list_questions` | Lists all survey questions stored in `data.db`. |
| `list_instrument_columns` | Lists all iMotions sensor properties stored in `data.db`. |
| `auto_determine_question_mapping` | Matches Qualtrics QIDs to question names from `Survey.xlsx` and `Survey.csv`. |
| `load_survey_data` | Loads or replaces the `FullSurvey` table in `data.db`. |
| `load_sensor_data` | Loads iMotions sensor files into `data.db` (supports tags, bounding boxes, and aggregation methods). |


## Thanks to GitBook

As an open source project, GitBook has provided our documentation site for free.  We appreciate their support. This documentation site will be published soon.

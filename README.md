# CBA CAB Lab 

This module is part of the UNO's CBA CAB Lab project to expand the labs usage to everyone interested in using it. It provides a set of tools that automatically map question data from Qualtrics to the data that is generated through instruments (iMotions). In this process, it generates a SQLite database that can be used directly.  However, it also contains numerous helpful functions for selecting and filtering the data you want for analysis. This project is managed by Ben Smith, so please reach out to him if you have any questions.

## How do I install this module?

To install this module, you can use pip:
```
pip install CBACABLab
```

To install this module with conda, you can use the following command:

```
conda install -c tazzben -c conda-forge CBACABLab
```

If you don't yet have Python installed, we recommend installing Anaconda, which is a open-source distribution of Python that includes useful packages for data analysis. You can download Anaconda from [here](https://www.anaconda.com/products/distribution). We also recommend you install Microsoft [Visual Studio Code](https://code.visualstudio.com/) to work with notebook files.

The primary way you should use this module is following the analysis.ipynb notebook, which is included in this repository and with the data from the lab. This notebook will walk you through the process of loading your data, filtering it, and exporting it for analysis.

## Using the Notebook Provided by CBA CAB Lab

In the notebook settings, set `STUDY_DIR` to the folder containing `Survey.xlsx`, `Survey.csv`, and `sensorData`. Its default, `.`, is the kernel's current working directory, which may differ from the notebook's folder. The loaders also accept absolute or relative paths and `Path` objects, and expand `~` to the home directory. 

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

This information is also availble when typing in the method name within Visual Studio code.

## Using CBACABLab with AI Assistants (MCP) (Experimental and not recommended for production use)

`CBACABLab` includes a built-in **Model Context Protocol (MCP)** server so you can parse Qualtrics and iMotions files, inspect available variables, and export panel datasets using natural language in **Visual Studio Code** or **Claude Desktop**—without writing Python scripts or notebooks.  This is not the recommended way to use `CBACABLab` but might make sense in automation pipelines.  Moreover, the use of the package is not as customizable as writing your own scripts or notebooks, so we recommend using the notebook for most use cases.

All processing runs **locally on your computer**; your survey and biometric sensor files are never uploaded to an external server.

### 1. Install CBACABLab

MCP support is included automatically when you install or update `CBACABLab`:

* **Using pip:**
  ```bash
  pip install CBACABLab
  ```
* **Using Conda / Anaconda:**
  ```bash
  conda install -c tazzben -c conda-forge CBACABLab
  ```

Next, activate the Python or Conda environment where you installed `CBACABLab` and find the full path to its `python` executable (you will paste this into your AI tool's configuration so it launches the right environment):

* **macOS / Linux:**
  ```bash
  which python
  ```
* **Windows (Anaconda Prompt):**
  ```cmd
  where python
  ```

---

### 2. Configure Visual Studio Code

1. Open your study folder in VS Code.
2. Create a file named `.vscode/mcp.json` in that folder (or run **MCP: Open User Configuration** from the Command Palette `Ctrl+Shift+P` / `Cmd+Shift+P` to enable it globally).
3. Add the following configuration, replacing `/path/to/python` with the path from Step 1:

```json
{
  "servers": {
    "cbacablab": {
      "command": "/path/to/python",
      "args": ["-m", "CBACABLab.mcp_server"]
    }
  }
}
```

*(Note: On Windows, use double backslashes in JSON paths, e.g., `"C:\\Users\\YourName\\anaconda3\\envs\\cablab\\python.exe"`.)*


---

### 3. Configure Claude Desktop

1. Open Claude Desktop and go to **Settings > Developer > Edit Config** to open `claude_desktop_config.json`:
   * **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
   * **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
2. Add the `cbacablab` server entry (replacing `/path/to/python` with the path from Step 1):

```json
{
  "mcpServers": {
    "cbacablab": {
      "command": "/path/to/python",
      "args": ["-m", "CBACABLab.mcp_server"]
    }
  }
}
```

3. Restart Claude Desktop.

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

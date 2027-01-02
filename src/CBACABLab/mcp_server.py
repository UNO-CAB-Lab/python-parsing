import contextlib
import os
import sys
from pathlib import Path
from typing import Any

# Disable tqdm progress bars before importing CBACABLab
os.environ.setdefault("TQDM_DISABLE", "1")

from fastmcp import FastMCP
import CBACABLab

mcp = FastMCP("CBACABLab")


def _resolve(base_dir: str, target: str) -> str:
    """Resolve target relative to base_dir unless target is already absolute."""
    return str((Path(base_dir).expanduser().resolve() / Path(target)).resolve())


def _panel_result(panel: Any, db_path: str, csv_path: str) -> dict[str, Any]:
    """Summarize an exported panel without returning respondent-level rows.

    Tool results may be sent to the AI client's model provider, so rows are included
    only when the person configuring the server sets CBACABLAB_MCP_PREVIEW=1. This is
    deliberately not a tool argument, which the assistant could set by itself.
    """
    result = {
        "status": "success",
        "database_path": db_path,
        "panel_csv_path": csv_path,
        "rows": int(len(panel)),
        "columns": list(panel.columns),
    }
    if os.environ.get("CBACABLAB_MCP_PREVIEW", "").strip().lower() in {"1", "true", "yes"}:
        result["preview_rows"] = panel.head(5).to_dict(orient="records")
    return result


def _require_db(base_dir: str, database_name: str) -> str:
    """Resolve the database path and verify it exists before querying."""
    db_path = _resolve(base_dir, database_name)
    if not Path(db_path).is_file():
        raise FileNotFoundError(
            f"SQLite database not found at '{db_path}'. "
            "Run `build_database_and_create_panel` (or `load_survey_data` / `load_sensor_data`) first."
        )
    return db_path


@mcp.tool
def list_questions(
    project_dir: str = ".",
    database_name: str = "data.db",
) -> list[str]:
    """Return an alphabetically sorted list of all distinct survey questions in the SQLite database's FullSurvey table.

    Use this discovery tool to inspect available question IDs/names before calling `create_panel_data` when you need to choose `question_level_columns` and `respondent_level_columns`. Requires `load_survey_data` or `build_database_and_create_panel` to have been run first.

    Args:
        project_dir: Path to the study folder (default: ".").
        database_name: Name or path of the SQLite database file (default: "data.db").
    """
    db_path = _require_db(project_dir, database_name)

    with contextlib.redirect_stdout(sys.stderr):
        return CBACABLab.ListQuestions(databaseName=db_path)


@mcp.tool
def list_instrument_columns(
    project_dir: str = ".",
    database_name: str = "data.db",
) -> list[str]:
    """Return an alphabetically sorted list of all distinct iMotions sensor/instrument columns in the SQLite database's InstrumentData table.

    Use this discovery tool to inspect available sensor measures (such as "Attention", "Joy", etc.) before calling `create_panel_data` to choose `instrument_properties`. Requires `load_sensor_data` or `build_database_and_create_panel` to have been run first.

    Args:
        project_dir: Path to the study folder (default: ".").
        database_name: Name or path of the SQLite database file (default: "data.db").
    """
    db_path = _require_db(project_dir, database_name)

    with contextlib.redirect_stdout(sys.stderr):
        return CBACABLab.ListInstrumentColumns(databaseName=db_path)


@mcp.tool
def build_database_and_create_panel(
    question_level_columns: list[str],
    respondent_level_columns: list[str],
    instrument_properties: list[str],
    project_dir: str = ".",
    survey_file: str = "Survey.xlsx",
    survey_csv_file: str = "Survey.csv",
    sensor_folder: str = "sensorData",
    database_name: str = "data.db",
    output_csv: str = "panel.csv",
    agg: str = "mean",
    low_memory: bool = False,
) -> dict[str, Any]:
    """Run the full CBACABLab pipeline: map question IDs, load Qualtrics survey and iMotions sensor data into SQLite (rebuilding the DB), and export panel data to CSV.

    Use this tool when starting from raw Qualtrics and iMotions files or when you want to rebuild the database from scratch. If the SQLite database already exists and you only want to adjust columns or instrument properties, use `create_panel_data` instead.

    Args:
        question_level_columns: Question IDs/names tied to sensor stimuli (e.g., ["Q1", "Q2", "Q3"]).
        respondent_level_columns: Respondent-level question IDs/names not tied to sensor data (e.g., ["Q4_4", "Q5_4", "Q6", "Q7"]).
        instrument_properties: iMotions sensor measures to include beyond pupil and gaze duration (e.g., ["Attention", "Joy"]).
        project_dir: Path to the study folder containing the survey files and sensorData directory.
        survey_file: Qualtrics Excel export filename or path (default: "Survey.xlsx").
        survey_csv_file: Qualtrics CSV export filename or path exported with 'Use internal IDs in header' (default: "Survey.csv").
        sensor_folder: Folder containing iMotions sensor files (default: "sensorData").
        database_name: Output SQLite database filename or path (default: "data.db").
        output_csv: Output CSV filename or path for the generated panel dataset (default: "panel.csv").
        agg: Aggregation function for sensor feature values: "mean", "median", "sum", "min", "max", "std", or "var".
        low_memory: Whether to use low memory mode when reading sensor CSV files.
    """
    xlsx_path = _resolve(project_dir, survey_file)
    csv_path = _resolve(project_dir, survey_csv_file)
    sensor_path = _resolve(project_dir, sensor_folder)
    db_path = _resolve(project_dir, database_name)
    out_csv_path = _resolve(project_dir, output_csv)

    with contextlib.redirect_stdout(sys.stderr):
        question_mapping = CBACABLab.AutoDetermineQuestionIdtoQuestionNameMapping(
            surveyName=xlsx_path,
            surveyCSVName=csv_path,
        )
        CBACABLab.LoadSurveyData(
            databaseName=db_path,
            surveyName=xlsx_path,
        )
        CBACABLab.LoadSensorData(
            databaseName=db_path,
            sensorFolder=sensor_path,
            rebuild=True,
            low_memory=low_memory,
            questionIdtoQuestionName=question_mapping,
            agg=agg,
        )
        panel = CBACABLab.CreatePanelData(
            question_level_columns=question_level_columns,
            respondent_level_columns=respondent_level_columns,
            instrumentProperties=instrument_properties,
            databaseName=db_path,
        )

    Path(out_csv_path).parent.mkdir(parents=True, exist_ok=True)
    panel.to_csv(out_csv_path, index=False)

    result = _panel_result(panel, db_path, out_csv_path)
    result["question_mapping"] = question_mapping
    return result


@mcp.tool
def auto_determine_question_mapping(
    project_dir: str = ".",
    survey_file: str = "Survey.xlsx",
    survey_csv_file: str = "Survey.csv",
) -> dict[str, str]:
    """Automatically determine the mapping from Qualtrics question IDs (QIDs) to question names.

    Args:
        project_dir: Path to the study folder.
        survey_file: Path to the Qualtrics Excel file (default: "Survey.xlsx").
        survey_csv_file: Path to the Qualtrics CSV file exported with internal IDs in the header (default: "Survey.csv").
    """
    xlsx_path = _resolve(project_dir, survey_file)
    csv_path = _resolve(project_dir, survey_csv_file)

    with contextlib.redirect_stdout(sys.stderr):
        return CBACABLab.AutoDetermineQuestionIdtoQuestionNameMapping(
            surveyName=xlsx_path,
            surveyCSVName=csv_path,
        )


@mcp.tool
def load_survey_data(
    project_dir: str = ".",
    database_name: str = "data.db",
    survey_file: str = "Survey.xlsx",
) -> dict[str, str]:
    """Load Qualtrics survey responses from an Excel file into the SQLite database (replaces the FullSurvey table).

    Args:
        project_dir: Path to the study folder.
        database_name: Name or path of the SQLite database file (default: "data.db").
        survey_file: Name or path of the Qualtrics Excel file (default: "Survey.xlsx").
    """
    db_path = _resolve(project_dir, database_name)
    xlsx_path = _resolve(project_dir, survey_file)

    with contextlib.redirect_stdout(sys.stderr):
        CBACABLab.LoadSurveyData(
            databaseName=db_path,
            surveyName=xlsx_path,
        )

    return {
        "status": "success",
        "database_path": db_path,
        "survey_file": xlsx_path,
    }


@mcp.tool
def load_sensor_data(
    project_dir: str = ".",
    database_name: str = "data.db",
    sensor_folder: str = "sensorData",
    bounded_boxes: list[Any] | None = None,
    tag: str = "default",
    rebuild: bool = False,
    low_memory: bool = False,
    question_id_to_question_name: dict[str, str] | None = None,
    agg: str = "mean",
) -> dict[str, Any]:
    """Load iMotions sensor data from a folder and insert it into the SQLite database.

    Args:
        project_dir: Path to the study folder.
        database_name: Name or path of the SQLite database file (default: "data.db").
        sensor_folder: Folder containing the iMotions sensor data (default: "sensorData").
        bounded_boxes: Optional list of bounding boxes to filter the sensor data.
        tag: Tag to associate with this batch of sensor data (default: "default").
        rebuild: Whether to drop and rebuild the sensor tables in the database (default: False).
        low_memory: Whether to use low memory mode when reading CSV files.
        question_id_to_question_name: Optional mapping dictionary from question IDs to question names.
        agg: Aggregation function for feature values ("mean", "median", "sum", "min", "max", "std", "var").
    """
    db_path = _resolve(project_dir, database_name)
    sensor_path = _resolve(project_dir, sensor_folder)

    with contextlib.redirect_stdout(sys.stderr):
        CBACABLab.LoadSensorData(
            databaseName=db_path,
            sensorFolder=sensor_path,
            boundedboxes=bounded_boxes,
            tag=tag,
            rebuild=rebuild,
            low_memory=low_memory,
            questionIdtoQuestionName=question_id_to_question_name,
            agg=agg,
        )

    return {
        "status": "success",
        "database_path": db_path,
        "sensor_folder": sensor_path,
        "tag": tag,
        "rebuild": rebuild,
    }


@mcp.tool
def create_panel_data(
    question_level_columns: list[str],
    respondent_level_columns: list[str],
    instrument_properties: list[str] | None = None,
    tag_filter: list[str] | None = None,
    project_dir: str = ".",
    database_name: str = "data.db",
    output_csv: str = "panel.csv",
) -> dict[str, Any]:
    """Create a panel dataset from an existing SQLite database and export it as a CSV file.

    Use this tool when `data.db` has already been built and you want to generate or regenerate panel CSVs with specific questions, instrument properties, or tags without re-parsing raw sensor files. If you do not know the exact column or property names in the database, call `list_questions` and `list_instrument_columns` first.

    Args:
        question_level_columns: List of question-level columns to include (e.g., ["Q1", "Q2", "Q3"]).
        respondent_level_columns: List of respondent-level columns to include (e.g., ["Q4_4", "Q5_4", "Q6", "Q7"]).
        instrument_properties: Instrument properties to include from the sensor data (e.g., ["Attention", "Joy"]).
        tag_filter: Optional list of sensor tags to include.
        project_dir: Path to the study folder.
        database_name: Name or path of the existing SQLite database file (default: "data.db").
        output_csv: Output CSV filename or path (default: "panel.csv").
    """
    db_path = _require_db(project_dir, database_name)
    out_csv_path = _resolve(project_dir, output_csv)

    with contextlib.redirect_stdout(sys.stderr):
        panel = CBACABLab.CreatePanelData(
            question_level_columns=question_level_columns,
            respondent_level_columns=respondent_level_columns,
            tagFilter=tag_filter,
            instrumentProperties=instrument_properties,
            databaseName=db_path,
        )

    Path(out_csv_path).parent.mkdir(parents=True, exist_ok=True)
    panel.to_csv(out_csv_path, index=False)

    return _panel_result(panel, db_path, out_csv_path)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()

import sqlite3
import shutil
from pathlib import Path

import matplotlib
import pandas as pd
import pytest

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import CBACABLab
from CBACABLab import Plots
from CBACABLab.LoadSQLData import _connect_database


ROOT = Path(__file__).resolve().parents[1]
AGREEMENT_SCALE = {
    "Strongly disagree": 0,
    "Somewhat disagree": 1,
    "Neither agree nor disagree": 2,
    "Somewhat agree": 3,
    "Strongly agree": 4,
}


@pytest.fixture(scope="module")
def sample_database(tmp_path_factory):
    work_dir = tmp_path_factory.mktemp("sample-data")
    database = work_dir / "sample #1?.db"
    sensor_folder = work_dir / "sensorData"
    sensor_folder.mkdir()
    shutil.copyfile(
        ROOT / "sensorData" / "001_00010.csv",
        sensor_folder / "001_00010.csv",
    )
    mapping = CBACABLab.AutoDetermineQuestionIdtoQuestionNameMapping(
        ROOT / "Survey.xlsx", ROOT / "Survey.csv"
    )

    CBACABLab.LoadSurveyData(databaseName=database, surveyName=ROOT / "Survey.xlsx")
    for tag in ("left", "right"):
        CBACABLab.LoadSensorData(
            databaseName=str(database),
            sensorFolder=sensor_folder if tag == "left" else str(sensor_folder) + "/",
            boundedboxes=[(0, 960, 0, 1080)] if tag == "left" else [(960, 1920, 0, 1080)],
            tag=tag,
            rebuild=tag == "left",
            questionIdtoQuestionName=mapping,
        )

    return {"database": str(database), "mapping": mapping}


def test_public_api_exports():
    public_functions = (
        "ProjectKDEPlot",
        "CreateLOESSPlots",
        "CreateMultipleLinePlots",
        "CreateMultipleLOESSPlots",
        "makeHeatMap",
        "SummaryStatisticsOfCounts",
        "SummaryStatisticsOfContinuous",
        "LoadSurveyData",
        "LoadSensorData",
        "AutoDetermineQuestionIdtoQuestionNameMapping",
        "ListQuestions",
        "LoadQuestionsWide",
        "LoadSurveyWithSensorDataLong",
        "LoadSurveyWithSensorDataWide",
        "ListInstrumentColumns",
        "ListLikertScales",
        "LikertToK",
        "AddLikertColumns",
        "CreatePanelData",
    )
    assert all(callable(getattr(CBACABLab, name, None)) for name in public_functions)


def test_sample_data_loading_and_sql_queries(sample_database):
    database = sample_database["database"]
    assert sample_database["mapping"]["QID1"] == "Q1"
    assert sample_database["mapping"]["QID4_4"] == "Q4_4"

    with sqlite3.connect(database) as connection:
        counts = {
            table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in ("FullSurvey", "SensorData", "InstrumentData")
        }
    assert counts["FullSurvey"] > 0
    assert counts["SensorData"] > 0
    assert counts["InstrumentData"] > 0

    questions = CBACABLab.ListQuestions(database)
    assert {"Q1", "Q2", "Q3", "Q4_4", "Q5_4"} <= set(questions)
    assert {"Attention", "Joy"} <= set(CBACABLab.ListInstrumentColumns(database))

    respondent_data = CBACABLab.LoadQuestionsWide(
        ["Q4_4", "Q5_4", "Q4_4"], databaseName=database
    )
    assert respondent_data.columns.tolist() == ["respondent_id", "Q4_4", "Q5_4"]
    assert respondent_data["respondent_id"].is_unique
    assert len(respondent_data) > 0

    wide = CBACABLab.LoadSurveyWithSensorDataWide(
        ["Q1", "Q2", "Q3"],
        databaseName=database,
        tagFilter=["left", "right"],
        instrumentProperties=["Attention", "Joy"],
    )
    assert {"response", "pupil_left", "pupil_right", "Attention_left", "Joy_right"} <= set(
        wide.columns
    )
    assert not wide.duplicated(["respondent_id", "question"]).any()

    long = CBACABLab.LoadSurveyWithSensorDataLong(
        ["Q1", "Q2", "Q3"],
        databaseName=database,
        tagFilter=["left", "right"],
        instrumentProperties=["Attention", "Joy"],
    )
    assert {
        "respondent_id",
        "question",
        "response",
        "tag",
        "pupil",
        "duration",
        "property",
        "value",
    } <= set(long.columns)
    assert {"left", "right"} <= set(long["tag"].dropna())


@pytest.mark.parametrize(
    "query",
    [
        lambda path: CBACABLab.ListQuestions(path),
        lambda path: CBACABLab.ListInstrumentColumns(path),
        lambda path: CBACABLab.LoadQuestionsWide(["Q1"], path),
        lambda path: CBACABLab.LoadSurveyWithSensorDataWide(["Q1"], path),
        lambda path: CBACABLab.LoadSurveyWithSensorDataLong(["Q1"], path),
    ],
)
def test_missing_query_database_is_not_created(tmp_path, query):
    database = tmp_path / "missing.db"
    with pytest.raises(FileNotFoundError, match="SQLite database") as exc:
        query(database)
    assert str(database) in str(exc.value)
    assert not database.exists()


def test_path_expansion_and_sqlite_connections(sample_database, tmp_path, monkeypatch):
    study = tmp_path / "study"
    study.mkdir()
    database = study / "data.db"
    shutil.copyfile(sample_database["database"], database)
    shutil.copyfile(ROOT / "Survey.xlsx", study / "Survey.xlsx")
    shutil.copyfile(ROOT / "Survey.csv", study / "Survey.csv")
    sensor_folder = study / "sensorData"
    sensor_folder.mkdir()
    shutil.copyfile(ROOT / "sensorData" / "001_00010.csv", sensor_folder / "001_00010.csv")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)

    mapping = CBACABLab.AutoDetermineQuestionIdtoQuestionNameMapping(
        "~/study/Survey.xlsx", Path("study/Survey.csv")
    )
    assert mapping["QID1"] == "Q1"
    CBACABLab.LoadSurveyData("~/study/data.db", "~/study/Survey.xlsx")
    CBACABLab.LoadSensorData(
        "study/data.db", "~/study/sensorData", questionIdtoQuestionName=mapping
    )
    assert "Q1" in CBACABLab.ListQuestions("~/study/data.db")
    assert "Q1" in CBACABLab.ListQuestions(Path("study/data.db"))
    assert "Q1" in CBACABLab.ListQuestions(database.as_uri() + "?mode=ro")

    with sqlite3.connect(database) as connection:
        assert "Q1" in CBACABLab.ListQuestions(connection)
        assert connection.execute("SELECT COUNT(*) FROM FullSurvey").fetchone()[0] > 0

    uri = "file:test_path_handling?mode=memory&cache=shared"
    with sqlite3.connect(uri, uri=True) as connection:
        connection.execute("CREATE TABLE FullSurvey (question TEXT)")
        connection.execute("INSERT INTO FullSurvey VALUES ('Q1')")
        connection.commit()
        assert CBACABLab.ListQuestions(uri) == ["Q1"]


def test_query_database_file_is_opened_read_only(sample_database):
    connection = _connect_database(sample_database["database"])
    try:
        with pytest.raises(sqlite3.OperationalError, match="readonly"):
            connection.execute("CREATE TABLE should_not_exist (value TEXT)")
    finally:
        connection.close()


def test_invalid_inputs_do_not_modify_database(sample_database, tmp_path):
    database = tmp_path / "data.db"
    shutil.copyfile(sample_database["database"], database)
    with sqlite3.connect(database) as connection:
        before = {
            table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in ("FullSurvey", "SensorData", "InstrumentData")
        }

    missing_survey = tmp_path / "missing.xlsx"
    with pytest.raises(FileNotFoundError, match="Survey Excel file") as exc:
        CBACABLab.LoadSurveyData(database, missing_survey)
    assert str(missing_survey) in str(exc.value)
    with pytest.raises(FileNotFoundError):
        CBACABLab.LoadSurveyData(tmp_path / "new.db", missing_survey)
    assert not (tmp_path / "new.db").exists()
    invalid_survey = tmp_path / "invalid.xlsx"
    pd.DataFrame({"iMotionsRespondent": [1, 2]}).to_excel(invalid_survey, index=False)
    with pytest.raises(ValueError, match="User Language"):
        CBACABLab.LoadSurveyData(database, invalid_survey)
    with pytest.raises(FileNotFoundError, match="Survey CSV file"):
        CBACABLab.AutoDetermineQuestionIdtoQuestionNameMapping(
            ROOT / "Survey.xlsx", tmp_path / "missing.csv"
        )
    missing_folder = tmp_path / "missing-sensors"
    with pytest.raises(FileNotFoundError, match="Sensor folder") as exc:
        CBACABLab.LoadSensorData(database, missing_folder, rebuild=True)
    assert str(missing_folder) in str(exc.value)
    with pytest.raises(NotADirectoryError, match="Sensor folder"):
        CBACABLab.LoadSensorData(database, ROOT / "Survey.csv", rebuild=True)

    with sqlite3.connect(database) as connection:
        after = {
            table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in before
        }
    assert after == before


def test_likert_and_panel_data_api(sample_database):
    assert "agree5" in CBACABLab.ListLikertScales()
    scales = CBACABLab.ListLikertScales(show_values=True)
    assert "agree5" in dict(scales)
    assert dict(scales)["agree5"]["Strongly agree"] == 4

    responses = pd.Series(
        ["Strongly disagree", " Neither agree nor disagree ", "Strongly agree", None]
    )
    k, bound = CBACABLab.LikertToK(responses, AGREEMENT_SCALE)
    assert k.tolist() == [0, 2, 4]
    assert bound == 4

    panel = CBACABLab.CreatePanelData(
        question_level_columns=["Q1", "Q2", "Q3"],
        respondent_level_columns=["Q4_4", "Q5_4", "Q6", "Q7"],
        tagFilter=["left", "right"],
        instrumentProperties=["Attention", "Joy"],
        databaseName=sample_database["database"],
    )
    required = {
        "respondent_id",
        "question",
        "response",
        "Q4_4",
        "Q5_4",
        "Q6",
        "Q7",
        "pupil_left",
        "duration_right",
    }
    assert required <= set(panel.columns)
    assert set(panel["question"]) == {"Q1", "Q2", "Q3"}
    assert not panel.duplicated(["respondent_id", "question"]).any()
    assert panel[["pupil_left", "pupil_right"]].notna().any().any()

    scale_labels = {label.lower() for label in AGREEMENT_SCALE}
    valid = panel.loc[
        panel["response"].astype("string").str.strip().str.lower().isin(scale_labels)
    ]
    likert_panel = CBACABLab.AddLikertColumns(
        valid, {question: AGREEMENT_SCALE for question in ("Q1", "Q2", "Q3")}
    )
    assert {"k", "bound"} <= set(likert_panel.columns)
    assert set(likert_panel["bound"]) == {4}
    assert likert_panel["k"].between(0, 4).all()


def test_summary_statistics_api(tmp_path):
    data = pd.DataFrame(
        {"category": ["A", "B", "A", None], "score": [1.0, 2.0, 3.0, 4.0]}
    )
    prefix = str(tmp_path / "summary")

    assert CBACABLab.SummaryStatisticsOfCounts(data, ["category"], save=prefix) is None
    assert CBACABLab.SummaryStatisticsOfContinuous(data, ["score"], save=prefix) is None
    assert (tmp_path / "summary_category_distribution.csv").is_file()
    assert (tmp_path / "summary_score_distribution.csv").is_file()


def test_plotting_api(tmp_path, monkeypatch):
    monkeypatch.setattr(Plots.plt, "show", lambda: None)
    data = pd.DataFrame(
        {
            "x": range(1, 9),
            "response": [2, 3, 5, 4, 6, 8, 7, 9],
            "other": [9, 7, 8, 6, 5, 4, 3, 2],
        }
    )

    plot_calls = (
        (
            "loess",
            CBACABLab.CreateLOESSPlots,
            (data.copy(), "x", "response", [0.8]),
        ),
        (
            "multiple_loess",
            CBACABLab.CreateMultipleLOESSPlots,
            (data.copy(), "x", ["response"], [0.8]),
        ),
        (
            "lines",
            CBACABLab.CreateMultipleLinePlots,
            (data.copy(), "x", ["response", "other"]),
        ),
    )
    try:
        for name, plot, args in plot_calls:
            plot(*args, save=str(tmp_path / name))

        CBACABLab.ProjectKDEPlot(
            [data["response"], data["other"]],
            labels=["response", "other"],
            mean=True,
            save=str(tmp_path / "kde"),
        )
        display_data = pd.DataFrame(
            [[0.1, 0.2], [0.3, 0.4]],
            index=["Q1_marginal", "Q2_marginal"],
            columns=["a", "b"],
        )
        heatmap_data = pd.DataFrame(
            [[1.0, 2.0], [3.0, 4.0]],
            index=["Q1", "Q2"],
            columns=["a", "b"],
        )
        CBACABLab.makeHeatMap(
            display_data,
            heatmap_data,
            xlabel="Question",
            ylabel="Group",
            title="Sample heatmap",
            save=str(tmp_path / "heatmap"),
        )
    finally:
        plt.close("all")

    for name in ("loess", "multiple_loess", "lines", "kde", "heatmap"):
        assert (tmp_path / f"{name}.pdf").is_file()
        assert (tmp_path / f"{name}.svg").is_file()

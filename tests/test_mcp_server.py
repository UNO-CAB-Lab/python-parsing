from pathlib import Path

import pytest

from CBACABLab import mcp_server


ROOT = Path(__file__).resolve().parents[1]
COLUMNS = {
    "question_level_columns": ["Q1", "Q2", "Q3"],
    "respondent_level_columns": ["Q6", "Q7"],
}


@pytest.fixture(scope="module")
def study_dir(tmp_path_factory):
    study = tmp_path_factory.mktemp("study")
    sensor_folder = study / "sensorData"
    sensor_folder.mkdir()
    for name in ("Survey.xlsx", "Survey.csv", "sensorData/001_00010.csv"):
        (study / name).write_bytes((ROOT / name).read_bytes())
    return study


def _run_panel_tools(study):
    built = mcp_server.build_database_and_create_panel(
        **COLUMNS, instrument_properties=["Joy"], project_dir=str(study)
    )
    created = mcp_server.create_panel_data(
        **COLUMNS, instrument_properties=["Joy"], project_dir=str(study)
    )
    return built, created


@pytest.mark.parametrize("setting", [None, "", "0", "false"])
def test_panel_tools_omit_respondent_rows_by_default(study_dir, monkeypatch, setting):
    if setting is None:
        monkeypatch.delenv("CBACABLAB_MCP_PREVIEW", raising=False)
    else:
        monkeypatch.setenv("CBACABLAB_MCP_PREVIEW", setting)

    built, created = _run_panel_tools(study_dir)

    summary = {"status", "database_path", "panel_csv_path", "rows", "columns"}
    assert set(built) == summary | {"question_mapping"}
    assert set(created) == summary
    assert created["rows"] > 0
    assert Path(created["panel_csv_path"]).is_file()


def test_panel_tools_include_rows_when_opted_in(study_dir, monkeypatch):
    monkeypatch.setenv("CBACABLAB_MCP_PREVIEW", "1")

    for result in _run_panel_tools(study_dir):
        assert 0 < len(result["preview_rows"]) <= 5
        assert "respondent_id" in result["preview_rows"][0]

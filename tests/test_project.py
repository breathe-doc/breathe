from __future__ import annotations

from types import SimpleNamespace

import pytest

from breathe.project import (
    NoDefaultProjectError,
    ProjectError,
    ProjectInfo,
    ProjectInfoFactory,
)


def _make_factory(tmp_path, default_project=""):
    app = SimpleNamespace(
        confdir=str(tmp_path),
        srcdir=str(tmp_path),
        doctreedir=str(tmp_path / "_build" / "doctrees"),
        config=SimpleNamespace(
            breathe_build_directory="",
            breathe_default_project=default_project,
        ),
    )
    return app, ProjectInfoFactory(app)


def test_retrieve_project_info_for_auto_missing_project_raises_project_error(tmp_path):
    _, factory = _make_factory(tmp_path)

    with pytest.raises(
        ProjectError,
        match="Unable to find project 'tuna' in breathe_projects_source dictionary",
    ):
        factory.retrieve_project_info_for_auto({"project": "tuna"})


def test_retrieve_project_info_for_auto_no_default_raises_no_default_project_error(tmp_path):
    _, factory = _make_factory(tmp_path, default_project="")

    with pytest.raises(NoDefaultProjectError):
        factory.retrieve_project_info_for_auto({})


def test_retrieve_project_info_for_auto_returns_stored_project(tmp_path):
    app, factory = _make_factory(tmp_path, default_project="tuna")
    expected = ProjectInfo(app, "tuna", str(tmp_path / "xml"), "src", "tuna")
    factory.store_project_info_for_auto("tuna", expected)

    assert factory.retrieve_project_info_for_auto({}) is expected
    assert factory.retrieve_project_info_for_auto({"project": "tuna"}) is expected

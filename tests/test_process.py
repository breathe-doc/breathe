from __future__ import annotations

from types import SimpleNamespace

import pytest

from breathe.process import AutoDoxygenProcessHandle
from breathe.project import ProjectError, ProjectInfoFactory


def _make_handle(tmp_path):
    app = SimpleNamespace(
        confdir=str(tmp_path),
        srcdir=str(tmp_path),
        doctreedir=str(tmp_path / "_build" / "doctrees"),
        config=SimpleNamespace(breathe_build_directory="", breathe_default_project=""),
    )
    factory = ProjectInfoFactory(app)
    recorded_calls = []

    def run_process(cmd, cwd=None, shell=False):
        recorded_calls.append((cmd, cwd, shell))

    def write_file(directory, filename, content):
        pass

    return AutoDoxygenProcessHandle(run_process, write_file, factory), factory, recorded_calls


@pytest.mark.parametrize(
    "bad_source",
    [
        {"tuna": "xml/"},
        {"c_code": ["ctl.c", "ctl.h", "gpiod.h"]},
        {"c_code": ["only_one.c"]},
        {"proj": ("src", "single_file.h")},
        {"proj": 123},
        ["not_a_mapping"],
    ],
)
def test_generate_xml_rejects_malformed_projects_source(tmp_path, bad_source):
    handle, _, _ = _make_handle(tmp_path)

    with pytest.raises(ProjectError, match="breathe_projects_source"):
        handle.generate_xml(bad_source, {}, {})


def test_generate_xml_accepts_valid_projects_source(tmp_path):
    handle, factory, recorded_calls = _make_handle(tmp_path)

    handle.generate_xml({"tuna": ("src", ["a.h", "b.h"])}, {}, {})

    assert len(recorded_calls) == 1
    info = factory.retrieve_project_info_for_auto({"project": "tuna"})
    assert info.name() == "tuna"

from __future__ import annotations

import ast
from pathlib import Path
from types import SimpleNamespace

from breathe import file_state_cache, path_handler, project


def _forbid_resolve(monkeypatch):
    def fail_resolve(self, strict=False):
        raise AssertionError("Path.resolve() must not be called")

    monkeypatch.setattr(Path, "resolve", fail_resolve)


def test_resolve_path_does_not_call_path_resolve(tmp_path, monkeypatch):
    _forbid_resolve(monkeypatch)
    confdir = tmp_path / "docs"
    confdir.mkdir()
    app = SimpleNamespace(confdir=str(confdir))

    result = path_handler.resolve_path(app, "../xml", "index.xml")

    assert isinstance(result, Path)
    assert result == tmp_path / "xml" / "index.xml"


def test_file_state_cache_update_does_not_call_path_resolve(tmp_path, monkeypatch):
    _forbid_resolve(monkeypatch)
    xml_file = tmp_path / "index.xml"
    xml_file.write_text("<doxygenindex/>", encoding="utf-8")
    env = SimpleNamespace(docname="index")
    app = SimpleNamespace(env=env)

    file_state_cache.update(app, xml_file)

    expected_key = xml_file.as_posix()
    assert expected_key in env.breathe_file_state
    _, docnames = env.breathe_file_state[expected_key]
    assert docnames == {"index"}


def test_auto_project_info_abs_path_does_not_call_path_resolve(tmp_path, monkeypatch):
    _forbid_resolve(monkeypatch)
    confdir = tmp_path / "docs"
    confdir.mkdir()
    app = SimpleNamespace(confdir=str(confdir))
    info = project.AutoProjectInfo(app, "proj", "../src", str(tmp_path / "_build"), "proj")

    result = info.abs_path_to_source_file("header.h")

    assert isinstance(result, Path)
    assert result == tmp_path / "src" / "header.h"


def test_no_path_resolve_calls_in_sphinxrenderer():
    renderer_path = Path(__file__).parent.parent / "breathe" / "renderer" / "sphinxrenderer.py"
    tree = ast.parse(renderer_path.read_text(encoding="utf-8"))
    resolve_calls = [
        node.lineno
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "resolve"
    ]
    assert resolve_calls == []

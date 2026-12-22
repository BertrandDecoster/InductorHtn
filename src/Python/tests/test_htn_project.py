"""The tools work on this repo's samples, or on the project HTN_PROJECT_DIR / --project names."""

import json
import os
import subprocess
import sys

import pytest

import htn_project
from htn_linter import load_vocabulary


@pytest.fixture
def project(tmp_path, monkeypatch):
    """A project of one component, one level and a vocabulary of one forbidden word."""
    comp = tmp_path / "content" / "components" / "primitives" / "hop"
    level = tmp_path / "content" / "levels" / "meadow"
    comp.mkdir(parents=True)
    level.mkdir(parents=True)
    (comp / "src.htn").write_text("hop(?x) :- if(enemy(?x)), do(opHop(?x)).\nopHop(?x) :- del(), add(hasTag(?x, hopped)).\n")
    (comp / "manifest.json").write_text(json.dumps({"name": "hop", "version": "0.1.0", "layer": "primitive"}))
    (level / "level.htn").write_text("enemy(frog).\ngoals(hop(frog)).\n")
    (level / "manifest.json").write_text(json.dumps(
        {"name": "meadow", "version": "0.1.0", "layer": "level", "dependencies": ["primitives/hop"]}))
    (tmp_path / "words.md").write_text("## Agents\n\n| Fact | Meaning | Not |\n|---|---|---|\n| `enemy(?x)` | a foe | `gribble` |\n")
    (tmp_path / "content" / "htn_project.json").write_text('{"vocabulary": "../words.md"}')
    monkeypatch.delenv(htn_project.ENV_VAR, raising=False)
    return tmp_path / "content"


def cli(*args, **env):
    python = os.path.join(htn_project.TOOLS_ROOT, "src", "Python")
    return subprocess.run([sys.executable, "-m", "htn_components", *args], capture_output=True, text=True,
                          env=dict(os.environ, PYTHONPATH=python, **env))


def test_without_a_project_the_samples_are_used(monkeypatch):
    monkeypatch.delenv(htn_project.ENV_VAR, raising=False)
    assert htn_project.project_root() == htn_project.TOOLS_ROOT
    assert load_vocabulary()["words"]["ally"] == "companion"


def test_the_vocabulary_is_the_projects(project, monkeypatch):
    monkeypatch.setenv(htn_project.ENV_VAR, str(project))
    assert load_vocabulary()["words"] == {"gribble": "enemy"}
    (project / "htn_project.json").unlink()
    assert load_vocabulary()["words"] == {}


def test_the_cli_reads_the_project_from_the_option_or_the_variable(project):
    for out in (cli("--project", str(project), "status"), cli("status", HTN_PROJECT_DIR=str(project))):
        assert out.returncode == 0, out.stderr
        assert "primitives/hop" in out.stdout and "levels/meadow" in out.stdout and "puzzle1" not in out.stdout


def test_the_cli_plans_a_level_of_the_project(project):
    out = cli("--project", str(project), "check", str(project / "levels" / "meadow" / "level.htn"), "--goal", "hop(frog).")
    assert "opHop(frog)" in out.stdout, out.stdout + out.stderr


def test_a_folder_without_components_is_refused(tmp_path):
    out = cli("--project", str(tmp_path), "status")
    assert out.returncode != 0 and "no components/ folder" in out.stderr


def test_every_tool_lints_a_file_the_same(project, monkeypatch, capsys):
    """check, test/certify, the GUI and the MCP server: a word of a dependency is known, and a
    method in a level file is reported, whichever tool is asked."""
    import asyncio

    from htn_components import check, cli as components_cli
    from htn_linter import lint_file

    monkeypatch.setenv(htn_project.ENV_VAR, str(project))
    level = project / "levels" / "meadow" / "level.htn"
    (project / "components" / "primitives" / "hop" / "manifest.json").write_text(json.dumps(
        {"name": "hop", "version": "0.1.0", "layer": "primitive", "provides": ["hop/1", "opHop/1"]}))
    level.write_text("enemy(frog).\nleap(?x) :- if(enemy(?x)), do(hop(?x)).\ngoals(leap(frog)).\n")

    direct = [(d.line, d.severity, d.code) for d in check.lint_path(str(level))]
    assert "STY009" in [code for _, _, code in direct]
    assert not [d for d in direct if d[1] == "error"]
    assert [(d["line"], d["severity"], d["code"]) for d in lint_file(str(level))] == direct
    assert components_cli.run_linter(str(level))
    out = cli("--project", str(project), "check", "--fast", str(level)).stdout
    assert all(code in out for _, _, code in direct)

    sys.path.insert(0, os.path.join(htn_project.TOOLS_ROOT, "mcp-server"))
    server = pytest.importorskip("indhtn_mcp.server")
    said = json.loads(asyncio.run(server._h_lint(None, {"path": "levels/meadow/level.htn"}))[0].text)
    assert [(d["line"], d["severity"], d["code"]) for d in said["diagnostics"]] == direct
    missing = json.loads(asyncio.run(server._h_lint(None, {"path": "levels/none.htn"}))[0].text)
    assert missing["ok"] is False


def test_a_linter_that_cannot_run_is_no_pass(project, monkeypatch):
    from htn_components import check, cli as components_cli

    def broken(*_, **__):
        raise ImportError("no linter")
    monkeypatch.setattr(check, "lint_path", broken)
    assert not components_cli.run_linter(str(project / "levels" / "meadow" / "level.htn"))


def test_a_dry_run_writes_nothing(project):
    manifest = project / "components" / "primitives" / "hop" / "manifest.json"
    before = manifest.read_bytes()
    out = cli("--project", str(project), "certify", "primitives/hop", "--dry-run")
    assert "DRY RUN" in out.stdout, out.stdout + out.stderr
    assert manifest.read_bytes() == before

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

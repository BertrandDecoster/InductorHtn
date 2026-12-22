"""Where the tools' own files are, and where the project they work on is.

The tools (engine, linter, metrics, MCP server) live in this repo. The rulesets they work on can
live in another one: a *project* is a folder with `components/` and `levels/`. It is, in order:

1. `HTN_PROJECT_DIR`, which the CLI's `--project <dir>` sets;
2. this repo, whose rulesets are the tools' samples.

A project can hold an `htn_project.json`:

    {"vocabulary": "../docs/rules/vocabulary.md"}    relative to the project's folder

Without a vocabulary, the linter's word checks (STY004, STY008) find nothing to say.
"""

import json
import os

TOOLS_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ENV_VAR = "HTN_PROJECT_DIR"
CONFIG = "htn_project.json"


def project_root() -> str:
    """The project's folder. Read at each call, so `--project` can set it."""
    chosen = os.environ.get(ENV_VAR)
    return os.path.abspath(chosen) if chosen else TOOLS_ROOT


def use_project(path: str) -> None:
    """Work on the project at `path`, in this process and the ones it starts."""
    root = os.path.abspath(path)
    if not os.path.isdir(os.path.join(root, "components")):
        raise FileNotFoundError(f"{root} is no project: it has no components/ folder")
    os.environ[ENV_VAR] = root


def vocabulary_path() -> str:
    """The project's vocabulary, or "" when it names none."""
    root = project_root()
    try:
        with open(os.path.join(root, CONFIG), encoding="utf-8") as f:
            name = json.load(f).get("vocabulary", "")
    except OSError:
        return ""
    return os.path.abspath(os.path.join(root, name)) if name else ""

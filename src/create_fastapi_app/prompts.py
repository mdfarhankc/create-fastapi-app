from __future__ import annotations

import re
import keyword
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from rich.prompt import Confirm, Prompt

_VALID_NAME = re.compile(r"^[a-z][a-z0-9_]*$")


class Database(str, Enum):
    POSTGRES = "postgres"
    SQLITE = "sqlite"
    NONE = "none"


@dataclass
class ProjectAnswers:
    project_name: str
    database: Database
    auth: bool
    init_git: bool
    install_deps: bool

    @property
    def target_dir(self) -> Path:
        return Path.cwd() / self.project_name


def validate_project_name(name: str) -> str | None:
    """ Validate project name. """
    if not name:
        return "Project name cannot be empty."
    if not _VALID_NAME.match(name):
        return "Use lowercase letters, digits, and underscores; must start with a letter."
    if keyword.iskeyword(name):
        return f"'{name}' is a Python reserved keyword."
    return None


def validate_target_dir(name: str, cwd: Path) -> str | None:
    """ Check if target directory already exists. Return message if exists. """
    target = cwd / name
    if target.exists():
        return f"Directory '{target}' already exists."
    return None


def prompt_project_name(default: str | None = None) -> str:
    """ Ask prompt for the project name. """
    while True:
        name = Prompt.ask(
            "Project name",
            default=default
        )
        if (err := validate_project_name(name)) is not None:
            print(err)
            continue
        if (err := validate_target_dir(name, Path.cwd())) is not None:
            print(err)
            continue
        return name


def prompt_database() -> Database:
    """ Ask prompt for the database """
    choice = Prompt.ask(
        "Database",
        choices=[d.value for d in Database],
        default=Database.POSTGRES.value
    )
    return Database(choice)


def prompt_auth() -> bool:
    """ Ask Prompt for adding authentication. """
    return Confirm.ask("Include authentication (fastapi-fullauth)?", default=True)


def prompt_init_git() -> bool:
    """ Ask Prompt for initializing git. """
    return Confirm.ask("Initialize a git repository?", default=True)


def prompt_install_deps() -> bool:
    """ Ask Prompt for installing dependencies. """
    return Confirm.ask("Run 'uv sync' after scaffolding?", default=True)


def resolve_answers(
    *,
    project_name: str | None,
    database: Database | None,
    auth: bool | None,
    init_git: bool,
    install_deps: bool,
    yes: bool,
) -> ProjectAnswers:
    """Fill in any unspecified values via prompts, or use defaults if `yes`."""
    if project_name is None:
        if yes:
            raise ValueError(
                "Project name is required when using -y or --yes.")
        project_name = prompt_project_name()
    else:
        if (err := validate_project_name(project_name)) is not None:
            raise ValueError(err)
        if (err := validate_target_dir(project_name, Path.cwd())) is not None:
            raise ValueError(err)

    if database is None:
        database = Database.POSTGRES if yes else prompt_database()

    if auth is None:
        auth = True if yes else prompt_auth()

    return ProjectAnswers(
        project_name=project_name,
        database=database,
        auth=auth,
        init_git=init_git,
        install_deps=install_deps
    )

from __future__ import annotations

import typer
from rich.console import Console
from rich.table import Table

from create_fastapi_app.prompts import Database, resolve_answers


app = typer.Typer(
    name="create-fastapi-app",
    rich_markup_mode="rich",
    help="Scaffold a batteries-included FastAPI project.",
    no_args_is_help=False,
    add_completion=False
)

console = Console()


@app.command()
def main(
    project_name: str = typer.Argument(None, help="Name of the project."),
    database: Database = typer.Option(
        None, "--db", help="Database to wire up.", case_sensitive=False),
    auth: bool = typer.Option(None, "--auth/--no-auth",
                              help="Include fastapi-fullauth integration."),
    init_git: bool = typer.Option(
        True, "--git/--no-git", help="Run 'git init' in the new project."),
    install_deps: bool = typer.Option(
        True, "--install/--no-install", help="Run 'uv sync' in the new project."),
    yes: bool = typer.Option(False, "-y", "--yes",
                             help="Accept all defaults; never prompt."),
) -> None:
    """ Create a new fastapi project """
    try:
        answers = resolve_answers(
            project_name=project_name,
            database=database,
            auth=auth,
            init_git=init_git,
            install_deps=install_deps,
            yes=yes,
        )
    except ValueError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(code=1)

    table = Table(title="Project configuration", show_header=False)
    table.add_column("Setting", style="cyan")
    table.add_column("Value")
    table.add_row("Name", answers.project_name)
    table.add_row("Target", str(answers.target_dir))
    table.add_row("Database", answers.database.value)
    table.add_row("Auth", "yes" if answers.auth else "no")
    table.add_row("Git", "yes" if answers.init_git else "no")
    table.add_row("Install", "yes" if answers.install_deps else "no")
    console.print(table)


if __name__ == "__main__":
    app()

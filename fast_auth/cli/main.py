import asyncio
import importlib.util
import sys
from pathlib import Path

import typer

from fast_auth import FastAuth

app = typer.Typer()


@app.callback()
def cli() -> None:
    pass


@app.command("setup")
def setup_db(
    config: Path | None = typer.Option(None, "--config", "-c"),
    force: bool = typer.Option(False, "--force", "-f"),
) -> None:
    config_path = config or find_auth_config()
    if config_path is None:
        raise typer.BadParameter(
            "Could not find auth.py. Pass one with --config, or create "
            "auth.py in ./, ./app, ./lib, ./src, ./src/app, or ./src/lib."
        )

    try:
        auth = load_auth(config_path)
    except RuntimeError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(1) from exc

    database_url = getattr(auth.config, "database_url", None)
    if not database_url:
        raise typer.BadParameter("FastAuth database URL is not configured.")

    typer.echo(f"Using config: {config_path}")
    typer.echo(f"Database: {database_url}")
    if force:
        typer.echo("Force enabled: existing FastAuth tables will be recreated.")

    try:
        created_tables = asyncio.run(auth.adapter.setup_database(force=force))
    except RuntimeError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(1) from exc

    for table_name in created_tables:
        typer.echo(f"Created table: {table_name}")

    typer.echo("Done.")


def find_auth_config() -> Path | None:
    candidates = [
        Path("auth.py"),
        Path("app/auth.py"),
        Path("lib/auth.py"),
        Path("src/auth.py"),
        Path("src/app/auth.py"),
        Path("src/lib/auth.py"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def load_auth(config_path: Path):
    resolved_path = config_path.resolve()
    if not resolved_path.exists():
        raise typer.BadParameter(f"Config file does not exist: {config_path}")

    sys.path.insert(0, str(resolved_path.parent))
    spec = importlib.util.spec_from_file_location(
        "fast_auth_user_config",
        resolved_path,
    )
    if spec is None or spec.loader is None:
        raise typer.BadParameter(f"Could not load config file: {config_path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    auth = getattr(module, "auth", None)
    if auth is None:
        raise typer.BadParameter("Config file must define an `auth` variable.")

    if not isinstance(auth, FastAuth):
        raise typer.BadParameter("`auth` must be an instance of fast_auth.FastAuth.")

    return auth


def main() -> None:
    app()

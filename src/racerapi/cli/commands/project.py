from __future__ import annotations

import os
from pathlib import Path

import typer

from racerapi.cli.context import CLIContext, ProjectDB


def _project_root(name: str, ctx: CLIContext) -> Path:
    root = Path.cwd() / name
    if root.exists() and not ctx.force and not ctx.dry_run:
        raise typer.Exit(f"Project '{name}' already exists. Use --force to overwrite.")
    return root


def _write_project_files(root: Path, name: str, db: ProjectDB, ctx: CLIContext) -> None:
    """Create a minimal project using RacerAPI's supported public API."""
    package_name = name.replace("-", "_").lower()
    if not package_name.isidentifier():
        raise typer.BadParameter(
            "Project name must normalize to a valid Python package name"
        )

    if ctx.dry_run:
        typer.echo(f"[dry-run] create project scaffold at {root}")
        return

    health_root = root / "src" / package_name / "modules" / "health"
    health_root.mkdir(parents=True, exist_ok=True)
    (root / "tests").mkdir(parents=True, exist_ok=True)

    pyproject = f"""[project]
name = "{name}"
version = "0.1.0"
description = "{name} API built with RacerAPI"
requires-python = ">=3.11,<4.0"
license = "MIT"
dependencies = ["racerapi>=1.0.0,<2.0.0"]

[tool.poetry]
packages = [{{ include = "{package_name}", from = "src" }}]

[build-system]
requires = ["poetry-core>=1.9.0"]
build-backend = "poetry.core.masonry.api"
"""
    database_setting = (
        f"SQL_DATABASE_URL=sqlite+pysqlite:///./{package_name}.db\n"
        if db == ProjectDB.sql
        else f"MONGO_DATABASE_URL=mongodb://localhost:27017/{package_name}\n"
        if db == ProjectDB.mongo
        else ""
    )
    files = {
        "README.md": f"""# {name}

A Python API built with RacerAPI.

## Run

    poetry install
    poetry run uvicorn main:app --reload

Open /docs to explore the API.
""",
        "pyproject.toml": pyproject,
        ".env.example": "APP_ENV=dev\nLOG_LEVEL=INFO\n" + database_setting,
        "main.py": f'from {package_name}.main import app\n\n__all__ = ["app"]\n',
        f"src/{package_name}/__init__.py": '"""Application package."""\n',
        f"src/{package_name}/main.py": f"""import importlib
import pkgutil

from racerapi import create_app
from {package_name} import modules

for _, module_name, is_package in pkgutil.iter_modules(modules.__path__):
    if is_package and not module_name.startswith("_"):
        importlib.import_module("{package_name}.modules." + module_name + ".api")

app = create_app(title={name!r}, discover_builtin_modules=False)

__all__ = ["app"]
""",
        f"src/{package_name}/modules/__init__.py": '"""Application feature modules."""\n',
        f"src/{package_name}/modules/health/__init__.py": '"""Health feature module."""\n',
        f"src/{package_name}/modules/health/api.py": """from fastapi import APIRouter

from racerapi.modules.registry import register_router

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
def health() -> dict[str, str]:
    return {"status": "ok"}


register_router(router)
""",
    }
    for relative_path, content in files.items():
        target = root / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")


def new(
    ctx: typer.Context,
    name: str,
    db: str = typer.Option(
        "sql",
        "--db",
        help="Database setting for new project (sql, mongo, none).",
    ),
) -> None:
    """Create a new RacerAPI-compatible project."""
    context: CLIContext = ctx.obj
    if not name or any(
        char not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_"
        for char in name
    ):
        raise typer.BadParameter(
            "Project name may contain only letters, numbers, hyphens and underscores"
        )
    normalized = db.lower()
    if normalized not in {"sql", "mongo", "none"}:
        raise typer.BadParameter("--db must be one of: sql, mongo, none")
    db_choice = ProjectDB(normalized)
    root = _project_root(name, context)
    _write_project_files(root, name, db_choice, context)
    typer.echo(f"Created project {name}")


def dev(ctx: typer.Context) -> None:
    """Run the current project's application in development mode."""
    context: CLIContext = ctx.obj
    if context.dry_run:
        typer.echo("[dry-run] start development server")
        return

    import uvicorn

    os.environ["APP_ENV"] = context.env.value
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)


def start(ctx: typer.Context) -> None:
    """Run the current project's application in production mode."""
    context: CLIContext = ctx.obj
    if context.dry_run:
        typer.echo("[dry-run] start production server")
        return

    import uvicorn

    os.environ["APP_ENV"] = context.env.value
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)


def shell(ctx: typer.Context) -> None:
    """Open an interactive Python shell with the current application loaded."""
    context: CLIContext = ctx.obj
    if context.dry_run:
        typer.echo("[dry-run] launch interactive shell")
        return

    import code

    from main import app

    from racerapi.core.config import get_settings

    local_vars = {"app": app, "settings": get_settings()}
    code.interact(
        local=local_vars,
        banner="RacerAPI shell\nAvailable objects: app, settings",
    )

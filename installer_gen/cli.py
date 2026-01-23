from __future__ import annotations

import typer
from rich import print

from installer_gen.core.builder import build_project
from installer_gen.core.validator import validate_config
from installer_gen.config.defaults import default_config_text
from installer_gen.gui.wizard import run_wizard
from installer_gen.db.database import init_db

app = typer.Typer(add_completion=False, no_args_is_help=True)


@app.command()
def init(path: str = "installer.yml"):
    with open(path, "w", encoding="utf-8") as f:
        f.write(default_config_text())
    print(f"[green]Created[/green] {path}")


@app.command()
def validate(config: str = "installer.yml"):
    validate_config(config)
    print("[green]Config valid[/green]")


@app.command()
def build(
    config: str = "installer.yml",
    backend: str = typer.Option("nsis", help="nsis | inno"),
    out: str = typer.Option("build", help="Build directory"),
    compile: bool = typer.Option(True, help="Compile to .exe if compiler exists"),
):
    init_db()
    res = build_project(config_path=config, backend=backend, build_dir=out, do_compile=compile)
    print(f"[cyan]Spec:[/cyan] {res.spec_path}")
    print(f"[cyan]Payload:[/cyan] {res.payload_dir}")
    if res.exe_path:
        print(f"[green]EXE:[/green] {res.exe_path}")
    else:
        print("[yellow]EXE not created[/yellow] (compiler not found or compilation disabled).")


@app.command()
def gui():
    init_db()
    run_wizard()

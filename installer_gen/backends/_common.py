from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import List, Optional

from jinja2 import Environment, FileSystemLoader, select_autoescape


def get_env(templates_dir: Path) -> Environment:
    return Environment(
        loader=FileSystemLoader(str(templates_dir)),
        autoescape=select_autoescape(disabled_extensions=("j2",), default=False),
        trim_blocks=True,
        lstrip_blocks=True,
    )


def which(exe: str) -> Optional[str]:
    return shutil.which(exe)


def run_cmd(cmd: List[str], cwd: str, log_path: str) -> int:
    p = subprocess.run(
        cmd,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    Path(log_path).write_text(p.stdout, encoding="utf-8")
    return p.returncode

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Iterable


def prepare_payload(files: Iterable[dict], build_dir: str) -> str:
    payload = Path(build_dir) / "payload"
    if payload.exists():
        shutil.rmtree(payload)
    payload.mkdir(parents=True, exist_ok=True)

    for entry in files:
        src = Path(entry["source"])
        if not src.exists():
            raise FileNotFoundError(f"Source not found: {src}")
        dst = payload / src.name
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True)
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

    return str(payload.resolve())

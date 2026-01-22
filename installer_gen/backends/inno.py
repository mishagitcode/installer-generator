from __future__ import annotations

import shutil

from pathlib import Path
from typing import Optional, Tuple

from installer_gen.backends._common import get_env, which, run_cmd
from installer_gen.patterns.backend_bridge import InstallerBackend
from installer_gen.config.models import InstallerConfig


def find_iscc() -> str | None:
    p = shutil.which("iscc")
    if p:
        return p
    p = shutil.which("ISCC")
    if p:
        return p

    candidates = [
        r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
        r"C:\Program Files\Inno Setup 6\ISCC.exe",
    ]
    for c in candidates:
        if Path(c).exists():
            return c
    return None


class InnoBackend(InstallerBackend):
    def generate_and_compile(
        self, cfg: InstallerConfig, build_dir: str, do_compile: bool
    ) -> Tuple[str, Optional[str], Optional[str]]:
        b = Path(build_dir)
        specs = b / "installer_specs"
        logs = b / "logs"
        out = b / "output"
        payload = b / "payload"
        templates_dir = Path(__file__).resolve().parent.parent / "templates"

        env = get_env(templates_dir)
        tmpl = env.get_template("inno.iss.j2")

        spec_path = specs / f"{cfg.app.output_name}.iss"
        rendered = tmpl.render(
            cfg=cfg,
            build_dir=str(b.resolve()),
            output_dir=str(out.resolve()),
            logs_dir=str(logs.resolve()),
            payload_dir=str(payload.resolve()),
        )
        spec_path.write_text(rendered, encoding="utf-8")

        exe_path: Optional[str] = None
        log_path: Optional[str] = None

        if do_compile:
            iscc = find_iscc()
            log_path = str((logs / "build_inno.log").resolve())

            if not iscc:
                Path(log_path).write_text("ISCC not found by find_iscc()\n", encoding="utf-8")
                return str(spec_path.resolve()), None, log_path

            rc = run_cmd([iscc, str(spec_path.resolve())], cwd=str(b.resolve()), log_path=log_path)
            candidate = out / f"{cfg.app.output_name}.exe"
            if rc == 0 and candidate.exists():
                exe_path = str(candidate.resolve())

        return str(spec_path.resolve()), exe_path, log_path

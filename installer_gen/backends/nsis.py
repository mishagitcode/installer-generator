from __future__ import annotations

from pathlib import Path
from typing import Optional, Tuple

from installer_gen.backends._common import get_env, which, run_cmd
from installer_gen.patterns.backend_bridge import InstallerBackend
from installer_gen.config.models import InstallerConfig


class NSISBackend(InstallerBackend):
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
        tmpl = env.get_template("nsis.nsi.j2")

        spec_path = specs / f"{cfg.app.output_name}.nsi"
        rendered = tmpl.render(
            cfg=cfg,
            build_dir=str(b.resolve()),
            specs_dir=str(specs.resolve()),
            output_dir=str(out.resolve()),
            logs_dir=str(logs.resolve()),
            payload_dir=str(payload.resolve()),
        )
        spec_path.write_text(rendered, encoding="utf-8")

        exe_path: Optional[str] = None
        log_path: Optional[str] = None

        if do_compile:
            makensis = which("makensis")
            if makensis:
                log_path = str((logs / "build_nsis.log").resolve())
                rc = run_cmd([makensis, str(spec_path.resolve())], cwd=str(b.resolve()), log_path=log_path)
                candidate = out / f"{cfg.app.output_name}.exe"
                if rc == 0 and candidate.exists():
                    exe_path = str(candidate.resolve())

        return str(spec_path.resolve()), exe_path, log_path

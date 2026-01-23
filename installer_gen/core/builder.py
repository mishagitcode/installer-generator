from __future__ import annotations

import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional

from installer_gen.core.validator import validate_config
from installer_gen.core.payload import prepare_payload
from installer_gen.db.database import SessionLocal
from installer_gen.db.models import Project, Build as BuildRow, Artifact as ArtifactRow

from installer_gen.patterns.backend_factory import BackendFactory
from installer_gen.patterns.build_builder import BuildDirector, InstallerBuilder
from installer_gen.patterns.interpreter import PathInterpreter


@dataclass
class BuildResult:
    payload_dir: str
    spec_path: str
    exe_path: Optional[str]
    log_path: Optional[str]


def ensure_build_layout(build_dir: str) -> dict:
    b = Path(build_dir)
    (b / "installer_specs").mkdir(parents=True, exist_ok=True)
    (b / "payload").mkdir(parents=True, exist_ok=True)
    (b / "output").mkdir(parents=True, exist_ok=True)
    (b / "logs").mkdir(parents=True, exist_ok=True)
    return {
        "root": str(b.resolve()),
        "specs": str((b / "installer_specs").resolve()),
        "payload": str((b / "payload").resolve()),
        "output": str((b / "output").resolve()),
        "logs": str((b / "logs").resolve()),
    }


def stage_support_files(cfg, build_root: str) -> None:
    build_root_p = Path(build_root)

    lic_src = Path(cfg.license_file)
    if not lic_src.is_absolute():
        cfg_dir = Path.cwd()
        try:
            pass
        except Exception:
            pass
        lic_src = cfg_dir / cfg.license_file

    if not lic_src.exists():
        raise FileNotFoundError(
            f"License file not found: {cfg.license_file}. "
            f"Put LICENSE.txt in project root or set license_file in YAML."
        )

    lic_dst = build_root_p / "LICENSE.txt"
    shutil.copy2(lic_src, lic_dst)
    cfg.license_file = str(lic_dst.resolve())

    if getattr(cfg, "icon_file", None):
        icon_src = Path(cfg.icon_file)
        if not icon_src.is_absolute():
            icon_src = Path.cwd() / cfg.icon_file
        if not icon_src.exists():
            raise FileNotFoundError(f"Icon file not found: {cfg.icon_file}")
        icon_dst = build_root_p / icon_src.name
        shutil.copy2(icon_src, icon_dst)
        cfg.icon_file = str(icon_dst.resolve())


def build_project(config_path: str, backend: str, build_dir: str = "build", do_compile: bool = True) -> BuildResult:
    layout = ensure_build_layout(build_dir)

    cfg = validate_config(config_path)

    interp = PathInterpreter(backend)
    cfg.app.install_dir = interp.interpret_install_dir(cfg.app.install_dir)

    stage_support_files(cfg, layout["root"])

    payload_dir = prepare_payload([e.model_dump() for e in cfg.files], build_dir=layout["root"])

    session = SessionLocal()
    build_row: Optional[BuildRow] = None

    try:
        project = (
            session.query(Project)
            .filter_by(name=cfg.app.name, version=cfg.app.version)
            .first()
        )
        if not project:
            project = Project(name=cfg.app.name, vendor=cfg.app.publisher, version=cfg.app.version)
            session.add(project)
            session.commit()

        build_row = BuildRow(project_id=project.id, status="started", started_at=datetime.utcnow())
        session.add(build_row)
        session.commit()

        backend_impl = BackendFactory.create(backend)
        builder = InstallerBuilder(backend_impl)
        director = BuildDirector(builder)
        product = director.construct(cfg, build_dir=layout["root"], do_compile=do_compile)

        build_row.finished_at = datetime.utcnow()
        build_row.status = "success" if product.exe_path else "no_exe"
        build_row.log_path = product.log_path
        session.commit()

        session.add(ArtifactRow(build_id=build_row.id, type="payload", path=payload_dir, checksum=None))
        session.add(ArtifactRow(build_id=build_row.id, type="spec", path=product.spec_path, checksum=None))
        if product.log_path:
            session.add(ArtifactRow(build_id=build_row.id, type="log", path=product.log_path, checksum=None))
        if product.exe_path:
            session.add(ArtifactRow(build_id=build_row.id, type="installer", path=product.exe_path, checksum=None))
        session.commit()

        return BuildResult(payload_dir=payload_dir, spec_path=product.spec_path, exe_path=product.exe_path, log_path=product.log_path)

    except Exception:
        if build_row is not None:
            build_row.finished_at = datetime.utcnow()
            build_row.status = "failed"
            session.commit()
        raise
    finally:
        session.close()

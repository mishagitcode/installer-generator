from __future__ import annotations

from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase


def get_db_path(build_dir: str = "build") -> Path:
    b = Path(build_dir)
    b.mkdir(parents=True, exist_ok=True)
    return b / "installer.db"


DB_PATH = get_db_path("build")

engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def init_db() -> None:
    from installer_gen.db import models  # noqa: F401
    Base.metadata.create_all(bind=engine)

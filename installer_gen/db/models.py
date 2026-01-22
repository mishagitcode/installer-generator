from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime

from installer_gen.db.database import Base


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    vendor: Mapped[str]
    version: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    builds = relationship("Build", back_populates="project")


class BuildProfile(Base):
    __tablename__ = "build_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"))
    backend: Mapped[str]
    options_json: Mapped[str]

    project = relationship("Project")


class Build(Base):
    __tablename__ = "builds"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"))
    profile_id: Mapped[int | None] = mapped_column(ForeignKey("build_profiles.id"))
    started_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    finished_at: Mapped[datetime | None]
    status: Mapped[str]
    log_path: Mapped[str | None]

    project = relationship("Project", back_populates="builds")
    artifacts = relationship("Artifact", back_populates="build")


class Artifact(Base):
    __tablename__ = "artifacts"

    id: Mapped[int] = mapped_column(primary_key=True)
    build_id: Mapped[int] = mapped_column(ForeignKey("builds.id"))
    type: Mapped[str]
    path: Mapped[str]
    checksum: Mapped[str | None]

    build = relationship("Build", back_populates="artifacts")

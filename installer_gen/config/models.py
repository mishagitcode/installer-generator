from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field


class AppConfig(BaseModel):
    name: str = Field(..., min_length=1)
    version: str = Field(..., min_length=1)
    publisher: str = Field(..., min_length=1)
    install_dir: str = Field("$PROGRAMFILES\\ExampleApp")
    output_name: str = Field("Setup")


class FileEntry(BaseModel):
    source: str = Field(..., min_length=1)
    target: str = Field("$INSTDIR", min_length=1)


class ShortcutOptions(BaseModel):
    start_menu: bool = True
    desktop: bool = True


class InstallerConfig(BaseModel):
    app: AppConfig
    files: List[FileEntry] = Field(default_factory=list)
    shortcuts: ShortcutOptions = Field(default_factory=ShortcutOptions)
    icon_file: Optional[str] = None
    license_file: str = "LICENSE.txt"

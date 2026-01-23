from __future__ import annotations
from installer_gen.config.io import load_config
from installer_gen.config.models import InstallerConfig


def validate_config(path: str) -> InstallerConfig:
    data = load_config(path)
    cfg = InstallerConfig(**data)
    if not cfg.files:
        raise ValueError("Config must include at least one files entry")
    return cfg

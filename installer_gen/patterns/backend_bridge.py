from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional, Tuple
from installer_gen.config.models import InstallerConfig

# PATTERN: Bridge
# Abstraction: build flow
# Implementor: backend that renders/compiles installers


class InstallerBackend(ABC):
    @abstractmethod
    def generate_and_compile(
        self,
        cfg: InstallerConfig,
        build_dir: str,
        do_compile: bool,
    ) -> Tuple[str, Optional[str], Optional[str]]:
        raise NotImplementedError

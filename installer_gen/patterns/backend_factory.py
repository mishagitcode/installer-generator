from __future__ import annotations

from installer_gen.patterns.backend_bridge import InstallerBackend
from installer_gen.backends.nsis import NSISBackend
from installer_gen.backends.inno import InnoBackend


# PATTERN: Factory Method
class BackendFactory:
    @staticmethod
    def create(name: str) -> InstallerBackend:
        n = name.lower().strip()
        if n == "nsis":
            return NSISBackend()
        if n == "inno":
            return InnoBackend()
        raise ValueError("backend must be 'nsis' or 'inno'")

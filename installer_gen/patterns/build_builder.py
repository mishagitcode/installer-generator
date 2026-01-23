from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
from installer_gen.patterns.backend_bridge import InstallerBackend
from installer_gen.patterns.iterators import ArtifactCollection


# PATTERN: Builder
@dataclass
class BuildProduct:
    payload_dir: str
    spec_path: str
    exe_path: Optional[str]
    log_path: Optional[str]
    artifacts: ArtifactCollection


class InstallerBuilder:
    def __init__(self, backend: InstallerBackend):
        self.backend = backend
        self.product: Optional[BuildProduct] = None

    def build(self, cfg, build_dir: str, do_compile: bool) -> BuildProduct:
        spec_path, exe_path, log_path = self.backend.generate_and_compile(cfg, build_dir, do_compile)

        artifacts = ArtifactCollection()
        artifacts.add("spec", spec_path)
        if log_path:
            artifacts.add("log", log_path)
        if exe_path:
            artifacts.add("installer", exe_path)

        payload_dir = f"{build_dir}/payload"

        self.product = BuildProduct(
            payload_dir=payload_dir,
            spec_path=spec_path,
            exe_path=exe_path,
            log_path=log_path,
            artifacts=artifacts,
        )
        return self.product


# Director controls build steps
# PATTERN: Builder (Director)
class BuildDirector:
    def __init__(self, builder: InstallerBuilder):
        self.builder = builder

    def construct(self, cfg, build_dir: str, do_compile: bool) -> BuildProduct:
        return self.builder.build(cfg, build_dir, do_compile)

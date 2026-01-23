from __future__ import annotations


# PATTERN: Interpreter
# Interprets path variables for different installer ecosystems.

class PathInterpreter:
    def __init__(self, backend: str):
        self.backend = backend.lower().strip()

    def interpret_install_dir(self, s: str) -> str:
        if self.backend == "inno":
            return s.replace("$PROGRAMFILES", r"{pf}").replace("$INSTDIR", r"{app}")
        return s.replace("$PROGRAMFILES", r"$PROGRAMFILES").replace("$INSTDIR", r"$INSTDIR")

    def interpret_target(self, s: str) -> str:
        if self.backend == "inno":
            return s.replace("$INSTDIR", r"{app}")
        return s

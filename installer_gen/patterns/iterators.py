from __future__ import annotations
from dataclasses import dataclass
from typing import Iterator, List


# PATTERN: Iterator
@dataclass
class ArtifactItem:
    type: str
    path: str


class ArtifactCollection:
    def __init__(self):
        self._items: List[ArtifactItem] = []

    def add(self, type_: str, path: str) -> None:
        self._items.append(ArtifactItem(type_, path))

    def __iter__(self) -> Iterator[ArtifactItem]:
        return iter(self._items)

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class JsonMemory:
    """Small persistent key-value memory backed by a JSON file."""

    def __init__(self, path: Path | str = ".agent_memory.json") -> None:
        self.path = Path(path)
        self._data: dict[str, Any] = {}
        self.load()

    def load(self) -> None:
        if self.path.exists():
            self._data = json.loads(self.path.read_text(encoding="utf-8"))
        else:
            self._data = {}

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self._data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def remember(self, key: str, value: Any) -> None:
        self._data[key] = value
        self.save()

    def recall(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def all(self) -> dict[str, Any]:
        return dict(self._data)

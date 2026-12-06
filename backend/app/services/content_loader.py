from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from backend.app.config import CONTENT_DIR


class ContentStore:
    def __init__(self, content_dir: Path = CONTENT_DIR) -> None:
        self.content_dir = content_dir
        self._economy: dict[str, Any] = {}
        self._topics: dict[str, list[dict[str, Any]]] = {}
        self._topics_by_id: dict[str, dict[str, dict[str, Any]]] = {}
        self._materials: dict[str, list[dict[str, Any]]] = {}
        self._materials_by_id: dict[str, dict[str, dict[str, Any]]] = {}
        self._diagnostics: dict[str, list[dict[str, Any]]] = {}
        self._curricula: dict[str, dict[str, Any]] = {}
        self.reload()

    def reload(self) -> None:
        eco_path = self.content_dir / "economy.json"
        self._economy = json.loads(eco_path.read_text(encoding="utf-8")) if eco_path.exists() else {}

        for direction in ("ru_en", "en_ru"):
            d_path = self.content_dir / direction
            topics_file = d_path / "topics.json"
            mats_file = d_path / "materials.json"
            diag_file = d_path / "diagnostic.json"

            topics_raw = json.loads(topics_file.read_text(encoding="utf-8")) if topics_file.exists() else []
            topics = topics_raw["topics"] if isinstance(topics_raw, dict) and "topics" in topics_raw else topics_raw
            self._topics[direction] = topics
            self._topics_by_id[direction] = {t["id"]: t for t in topics}

            mats_raw = json.loads(mats_file.read_text(encoding="utf-8")) if mats_file.exists() else []
            mats = mats_raw["materials"] if isinstance(mats_raw, dict) and "materials" in mats_raw else mats_raw
            self._materials[direction] = mats
            self._materials_by_id[direction] = {m["id"]: m for m in mats}

            diag_raw = json.loads(diag_file.read_text(encoding="utf-8")) if diag_file.exists() else []
            diag = diag_raw["questions"] if isinstance(diag_raw, dict) and "questions" in diag_raw else diag_raw
            self._diagnostics[direction] = diag

            curr_file = d_path / "curriculum.json"
            self._curricula[direction] = (
                json.loads(curr_file.read_text(encoding="utf-8"))
                if curr_file.exists()
                else {"direction": direction, "sections": []}
            )

    @property
    def economy(self) -> dict[str, Any]:
        return self._economy

    def topics(self, direction: str) -> list[dict[str, Any]]:
        if not self._topics.get(direction):
            self.reload()
        return self._topics.get(direction, [])

    def topic(self, direction: str, topic_id: str) -> dict[str, Any] | None:
        if not self._topics_by_id.get(direction):
            self.reload()
        return self._topics_by_id.get(direction, {}).get(topic_id)

    def materials(self, direction: str) -> list[dict[str, Any]]:
        if not self._materials.get(direction):
            self.reload()
        return self._materials.get(direction, [])

    def material(self, direction: str, material_id: str) -> dict[str, Any] | None:
        if not self._materials_by_id.get(direction):
            self.reload()
        return self._materials_by_id.get(direction, {}).get(material_id)

    def diagnostic_bank(self, direction: str) -> list[dict[str, Any]]:
        if not self._diagnostics.get(direction):
            self.reload()
        return self._diagnostics.get(direction, [])

    def curriculum(self, direction: str) -> dict[str, Any]:
        if not self._curricula.get(direction):
            self.reload()
        return self._curricula.get(direction, {"direction": direction, "sections": []})

    def shop_item(self, item_id: str) -> dict[str, Any] | None:
        for item in self._economy.get("shop", []):
            if item["id"] == item_id:
                return item
        return None


@lru_cache
def get_content_store() -> ContentStore:
    return ContentStore()

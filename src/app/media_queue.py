from __future__ import annotations

import itertools
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

AUDIO_EXTS = (".wav", ".mp3", ".flac", ".m4a", ".aac", ".ogg")
VIDEO_EXTS = (".mp4", ".mkv", ".mov", ".avi", ".webm")

class MediaKind(Enum):
    AUDIO = "audio"
    VIDEO = "video"

class FileStatus(Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"

def kind_of(path: Path) -> MediaKind | None:
    ext = path.suffix.lower()
    if ext in AUDIO_EXTS:
        return MediaKind.AUDIO
    if ext in VIDEO_EXTS:
        return MediaKind.VIDEO
    return None

@dataclass
class QueueItem:
    id: int
    path: Path
    kind: MediaKind
    status: FileStatus = FileStatus.QUEUED
    message: str = ""
    output: Path | None = None

    @property
    def name(self) -> str:
        return self.path.name

    @property
    def type_label(self) -> str:
        return self.path.suffix.lstrip(".").upper()

@dataclass
class AddResult:
    added: int = 0
    duplicates: int = 0
    unsupported: int = 0

class MediaQueue:
    def __init__(self) -> None:
        self.items: list[QueueItem] = []
        self._ids = itertools.count(1)

    def add_paths(self, paths: list[str | Path]) -> AddResult:
        result = AddResult()
        known = {item.path for item in self.items}
        for raw in paths:
            path = Path(raw).expanduser().resolve()
            kind = kind_of(path)
            if kind is None:
                result.unsupported += 1
            elif path in known:
                result.duplicates += 1
            else:
                self.items.append(QueueItem(next(self._ids), path, kind))
                known.add(path)
                result.added += 1
        return result

    def remove(self, item_id: int) -> bool:
        for item in self.items:
            if item.id == item_id:
                if item.status is FileStatus.PROCESSING:
                    return False
                self.items.remove(item)
                return True
        return False

    def _move(self, item_id: int, delta: int) -> bool:
        for idx, item in enumerate(self.items):
            if item.id == item_id:
                target = idx + delta
                if target < 0 or target >= len(self.items):
                    return False
                if item.status is FileStatus.PROCESSING or self.items[target].status is FileStatus.PROCESSING:
                    return False
                self.items[idx], self.items[target] = self.items[target], self.items[idx]
                return True
        return False

    def move_up(self, item_id: int) -> bool:
        return self._move(item_id, -1)

    def move_down(self, item_id: int) -> bool:
        return self._move(item_id, 1)

    def clear(self) -> None:
        self.items = [i for i in self.items if i.status is FileStatus.PROCESSING]

    def reset_for_new_batch(self) -> list[QueueItem]:
        todo = [i for i in self.items if i.status is not FileStatus.DONE]
        for item in todo:
            item.status = FileStatus.QUEUED
            item.message = ""
        return todo
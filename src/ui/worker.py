from __future__ import annotations

import threading
from pathlib import Path

from PySide6.QtCore import QThread, Signal

try:
    from src.app.binaries import ProcessingCancelled
    from src.app.media_queue import QueueItem
    from src.app.pipeline import process_file
    from src.app.updater import check_for_updates
except ImportError:
    from app.binaries import ProcessingCancelled
    from app.media_queue import QueueItem
    from app.pipeline import process_file
    from app.updater import check_for_updates


class BatchWorker(QThread):
    item_started = Signal(int)
    item_stage = Signal(int, object)
    item_progress = Signal(int, float)
    item_finished = Signal(int, str)
    item_failed = Signal(int, str)
    item_cancelled = Signal(int)
    batch_finished = Signal(int, int, bool)

    def __init__(
        self,
        items: list[QueueItem],
        attenuation: int,
        output_dir: Path | None,
        performance_mode: str = "balanced",
        cpu_threads: int = 0,
        highpass_hz: int = 70,
    ) -> None:
        super().__init__()
        self.items = items
        self.attenuation = attenuation
        self.output_dir = output_dir
        self.performance_mode = performance_mode
        self.cpu_threads = cpu_threads
        self.highpass_hz = highpass_hz
        self._cancel_event = threading.Event()

    def request_cancel(self) -> None:
        self._cancel_event.set()

    def run(self) -> None:
        done = 0
        failed = 0
        for item in self.items:
            if self._cancel_event.is_set():
                break
            self.item_started.emit(item.id)
            try:
                out = process_file(
                    item.path,
                    attenuation=self.attenuation,
                    on_stage=lambda stage, item_id=item.id: self.item_stage.emit(item_id, stage),
                    output_dir=self.output_dir,
                    cancel_event=self._cancel_event,
                    performance_mode=self.performance_mode,
                    cpu_threads=self.cpu_threads if self.cpu_threads > 0 else None,
                    on_progress=lambda frac, item_id=item.id: self.item_progress.emit(item_id, frac),
                    highpass_hz=self.highpass_hz,
                )
                done += 1
                self.item_finished.emit(item.id, str(out))
            except ProcessingCancelled:
                self.item_cancelled.emit(item.id)
                break
            except Exception as exc:
                failed += 1
                self.item_failed.emit(item.id, str(exc))

        self.batch_finished.emit(done, failed, self._cancel_event.is_set())


class UpdateCheckWorker(QThread):
    result_ready = Signal(object, bool)

    def __init__(self, manual: bool = True) -> None:
        super().__init__()
        self.manual = manual

    def run(self) -> None:
        self.result_ready.emit(check_for_updates(), self.manual)

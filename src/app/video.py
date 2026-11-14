from __future__ import annotations

import logging
import shutil
import subprocess
import threading
from pathlib import Path

try:
    from src.app.binaries import get_ffmpeg_path, run_cancellable
except ImportError:
    from app.binaries import get_ffmpeg_path, run_cancellable

log = logging.getLogger("sukoon")


class Video:
    def __init__(self, video_path: str | Path, work_dir: str | Path | None = None):
        self.video_path = Path(video_path)
        self.video_title = self.video_path.stem
        base = Path(work_dir) if work_dir is not None else self.video_path.parent
        self.temp_path = base / "temp"
        self.output_path = base / "output"
        self.audio_path = self.temp_path / "extracted_audio.wav"
        ext = self.video_path.suffix.lower()
        out_ext = ext if ext in (".mp4", ".mkv", ".mov") else ".mp4"
        self.output_video_path = self.output_path / f"{self.video_title}{out_ext}"

    def _mkdir_temp(self) -> None:
        self.temp_path.mkdir(parents=True, exist_ok=True)

    def _mkdir_output(self) -> None:
        self.output_path.mkdir(parents=True, exist_ok=True)

    def _clean_temp(self) -> None:
        if self.temp_path.exists():
            shutil.rmtree(self.temp_path, ignore_errors=True)

    def extract_audio(self, cancel_event: threading.Event | None = None) -> Path:
        if not self.video_path.is_file():
            raise FileNotFoundError(self.video_path)

        self._mkdir_temp()
        try:
            run_cancellable(
                [
                    get_ffmpeg_path(),
                    "-i", str(self.video_path),
                    "-vn",
                    "-y",
                    "-ar", "48000",
                    "-acodec", "pcm_s16le",
                    str(self.audio_path),
                ],
                cancel_event=cancel_event,
            )
        except subprocess.CalledProcessError as exc:
            log.error("FFmpeg extract_audio failed for %s:\n%s", self.video_path, exc.stderr)
            raise
        return self.audio_path

    def stitch_audio(
        self,
        clean_audio_path: str | Path,
        cancel_event: threading.Event | None = None,
    ) -> Path:
        clean_audio_path = Path(clean_audio_path)
        if not clean_audio_path.is_file():
            raise FileNotFoundError(clean_audio_path)
        if not self.video_path.is_file():
            raise FileNotFoundError(self.video_path)

        self._mkdir_output()
        out_ext = self.output_video_path.suffix.lower()
        cmd = [
            get_ffmpeg_path(),
            "-i", str(self.video_path),
            "-i", str(clean_audio_path),
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-map", "0:s?",
            "-c:v", "copy",
            "-c:a", "aac",
            "-c:s", "mov_text" if out_ext in (".mp4", ".mov") else "copy",
            "-shortest",
        ]
        if out_ext in (".mp4", ".mov"):
            cmd += ["-movflags", "+faststart"]
        cmd += ["-y", str(self.output_video_path)]

        try:
            run_cancellable(cmd, cancel_event=cancel_event)
        except subprocess.CalledProcessError as exc:
            log.warning("FFmpeg stream-copy stitch failed for %s:\n%s", self.video_path, exc.stderr)
            raise
        self._clean_temp()
        return self.output_video_path

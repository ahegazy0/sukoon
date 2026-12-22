from __future__ import annotations

import logging
import os
import shutil
import subprocess
import tempfile
import threading
from enum import Enum
from pathlib import Path
from typing import Callable

import soundfile as sf

try:
    from src.app.binaries import (
        ProcessingCancelled,
        get_deep_filter_path,
        get_ffmpeg_path,
        run_cancellable,
    )
    from src.app.denoiser import DeNoiser
    from src.app.media_queue import MediaKind, kind_of
    from src.app.video import Video
except ImportError:
    from app.binaries import (
        ProcessingCancelled,
        get_deep_filter_path,
        get_ffmpeg_path,
        run_cancellable,
    )
    from app.denoiser import DeNoiser
    from app.media_queue import MediaKind, kind_of
    from app.video import Video

log = logging.getLogger("sukoon")


def setup_logging() -> Path:
    log_dir = Path.home() / ".sukoon"
    log_file = log_dir / "sukoon.log"
    if not log.handlers:
        log.setLevel(logging.INFO)
        fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
        try:
            log_dir.mkdir(parents=True, exist_ok=True)
            fh = logging.FileHandler(log_file, encoding="utf-8")
            fh.setFormatter(fmt)
            log.addHandler(fh)
        except OSError:
            pass
    return log_file


class Stage(Enum):
    PREPARING = ("Preparing file...", 0.05)
    EXTRACTING = ("Extracting audio...", 0.15)
    DENOISING = ("Removing background noise...", 0.30)
    REBUILDING = ("Rebuilding video...", 0.80)
    SAVING = ("Saving cleaned file...", 0.92)

    @property
    def label(self) -> str:
        return self.value[0]

    @property
    def fraction(self) -> float:
        return self.value[1]


class ProcessingError(Exception):
    """An error whose message is safe to show to the user."""


StageCallback = Callable[[Stage], None]
ProgressCallback = Callable[[float], None]


def resolve_threads(performance_mode: str = "balanced", cpu_threads: int | None = None) -> int | None:
    if cpu_threads is not None and cpu_threads > 0:
        return int(cpu_threads)
    cores = os.cpu_count() or 2
    if performance_mode == "eco":
        return max(1, cores // 4)
    if performance_mode == "balanced":
        return max(1, cores // 2)
    return None


def check_environment() -> list[str]:
    problems: list[str] = []
    try:
        get_ffmpeg_path()
    except FileNotFoundError as err:
        problems.append(str(err))

    try:
        df_path = get_deep_filter_path()
        if not os.access(df_path, os.X_OK):
            problems.append(f"DeepFilter at {df_path} is not executable (run: chmod +x {df_path})")
    except FileNotFoundError as err:
        problems.append(str(err))

    return problems


def unique_output_path(output_dir: Path, stem: str, suffix: str) -> Path:
    candidate = output_dir / f"{stem}_cleaned{suffix}"
    n = 2
    while candidate.exists():
        candidate = output_dir / f"{stem}_cleaned_{n}{suffix}"
        n += 1
    return candidate


def _is_ready_48k_wav(src: Path) -> bool:
    if src.suffix.lower() != ".wav":
        return False
    try:
        info = sf.info(str(src))
        return info.samplerate == 48000 and info.frames >= 32
    except Exception:
        return False


def _verify_video_output(path: Path) -> None:
    if not path.is_file() or path.stat().st_size == 0:
        raise ProcessingError("The rebuilt video file is empty.")
    try:
        subprocess.run(
            [get_ffmpeg_path(), "-v", "error", "-i", str(path), "-f", "null", "-t", "0.1", "-"],
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as exc:
        log.error("Video output verification failed for %s:\n%s", path, exc.stderr)
        raise ProcessingError("The rebuilt video could not be verified.") from exc


def _process_audio(
    src: Path,
    attenuation: int,
    work: Path,
    on_stage: StageCallback,
    cancel_event: threading.Event | None = None,
    threads: int | None = None,
    on_progress: ProgressCallback | None = None,
    highpass_hz: int = 70,
) -> Path:
    on_stage(Stage.PREPARING)
    if _is_ready_48k_wav(src):
        wav = src
    else:
        wav = work / "input.wav"
        cmd = [get_ffmpeg_path(), "-y"]
        if threads:
            cmd += ["-threads", str(threads)]
        cmd += ["-i", str(src), "-vn", "-ar", "48000", "-acodec", "pcm_s16le", str(wav)]
        run_cancellable(cmd, cancel_event=cancel_event)

    on_stage(Stage.DENOISING)
    return DeNoiser(highpass_hz=highpass_hz).run(
        wav,
        attenuation_limit=attenuation,
        work_dir=work,
        cancel_event=cancel_event,
        threads=threads,
        on_progress=on_progress,
    )


def _process_video(
    src: Path,
    attenuation: int,
    work: Path,
    on_stage: StageCallback,
    cancel_event: threading.Event | None = None,
    threads: int | None = None,
    on_progress: ProgressCallback | None = None,
    highpass_hz: int = 70,
) -> Path:
    on_stage(Stage.PREPARING)
    video = Video(src, work_dir=work)

    on_stage(Stage.EXTRACTING)
    audio = video.extract_audio(cancel_event=cancel_event)

    on_stage(Stage.DENOISING)
    cleaned = DeNoiser(highpass_hz=highpass_hz).run(
        audio,
        attenuation_limit=attenuation,
        work_dir=work,
        cancel_event=cancel_event,
        threads=threads,
        on_progress=on_progress,
    )

    on_stage(Stage.REBUILDING)
    try:
        rebuilt = video.stitch_audio(cleaned, cancel_event=cancel_event)
    except subprocess.CalledProcessError:
        log.warning("Stream copy failed for %s; re-encoding video as H.264 MP4", src)
        rebuilt = work / "reencoded.mp4"
        cmd = [get_ffmpeg_path(), "-y"]
        if threads:
            cmd += ["-threads", str(threads)]
        cmd += [
            "-i", str(src), "-i", str(cleaned),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-crf", "18",
            "-preset", "veryfast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-movflags", "+faststart", "-shortest",
            str(rebuilt),
        ]
        run_cancellable(cmd, cancel_event=cancel_event)

    _verify_video_output(rebuilt)
    return rebuilt


def _friendly(exc: Exception) -> str:
    if isinstance(exc, ProcessingError):
        return str(exc)
    if isinstance(exc, subprocess.CalledProcessError):
        tool = Path(str(exc.cmd[0])).name if exc.cmd else "a tool"
        if "deep-filter" in tool:
            return "Noise removal failed. The audio may be corrupted or unsupported."
        return f"{tool} failed while processing this file."
    if isinstance(exc, FileNotFoundError):
        return str(exc)
    if isinstance(exc, PermissionError):
        return "Permission denied. Check access to the file and destination folder."
    if isinstance(exc, ValueError):
        return f"This file cannot be processed: {exc}"
    return "Something went wrong while processing this file."


_AUDIO_CODEC_ARGS: dict[str, list[str]] = {
    ".mp3": ["-c:a", "libmp3lame", "-q:a", "2"],
    ".m4a": ["-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"],
    ".aac": ["-c:a", "aac", "-b:a", "192k"],
    ".flac": ["-c:a", "flac"],
    ".ogg": ["-c:a", "libvorbis", "-q:a", "5"],
}


def _save_audio_output(
    produced: Path,
    dest: Path,
    threads: int | None = None,
    cancel_event: threading.Event | None = None,
) -> None:
    ext = dest.suffix.lower()
    codec_args = _AUDIO_CODEC_ARGS.get(ext)
    if codec_args is None:
        shutil.copy2(produced, dest)
        return

    cmd = [get_ffmpeg_path(), "-y"]
    if threads:
        cmd += ["-threads", str(threads)]
    cmd += ["-i", str(produced), *codec_args, str(dest)]
    run_cancellable(cmd, cancel_event=cancel_event)


def process_file(
    src: Path,
    attenuation: int,
    on_stage: StageCallback,
    output_dir: Path | None = None,
    cancel_event: threading.Event | None = None,
    performance_mode: str = "balanced",
    cpu_threads: int | None = None,
    on_progress: ProgressCallback | None = None,
    highpass_hz: int = 70,
) -> Path:
    src = Path(src)
    kind = kind_of(src)
    if kind is None:
        raise ProcessingError("This file type is not supported.")
    if not src.is_file():
        raise ProcessingError("The file no longer exists.")

    threads = resolve_threads(performance_mode, cpu_threads)
    work = Path(tempfile.mkdtemp(prefix="sukoon_"))
    try:
        if kind is MediaKind.AUDIO:
            produced = _process_audio(
                src, attenuation, work, on_stage,
                cancel_event=cancel_event, threads=threads, on_progress=on_progress, highpass_hz=highpass_hz,
            )
            suffix = src.suffix.lower()
        else:
            produced = _process_video(
                src, attenuation, work, on_stage,
                cancel_event=cancel_event, threads=threads, on_progress=on_progress, highpass_hz=highpass_hz,
            )
            suffix = produced.suffix or ".mp4"

        on_stage(Stage.SAVING)
        out_dir = Path(output_dir) if output_dir else src.parent
        out_dir.mkdir(parents=True, exist_ok=True)
        dest = unique_output_path(out_dir, src.stem, suffix)
        if kind is MediaKind.AUDIO:
            _save_audio_output(produced, dest, threads=threads, cancel_event=cancel_event)
        else:
            shutil.copy2(produced, dest)
        if not dest.is_file() or dest.stat().st_size == 0:
            raise ProcessingError("The output file was not created. Please try again.")
    except ProcessingCancelled:
        log.info("Processing cancelled for %s", src)
        raise
    except Exception as exc:
        log.exception("Processing failed for %s", src)
        if isinstance(exc, ProcessingError):
            raise
        raise ProcessingError(_friendly(exc)) from exc
    finally:
        shutil.rmtree(work, ignore_errors=True)

    log.info("Saved %s", dest)
    return dest

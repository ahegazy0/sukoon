from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys
import threading
from pathlib import Path


class ProcessingCancelled(Exception):
    """Raised when the user cancels an active processing job."""


def get_base_dir() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parents[2]


def subprocess_kwargs() -> dict:
    if sys.platform == "win32":
        return {"creationflags": subprocess.CREATE_NO_WINDOW}
    return {}


def run_cancellable(
    cmd: list[str],
    cancel_event: threading.Event | None = None,
    env_overrides: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, **env_overrides} if env_overrides else None
    if cancel_event is None:
        return subprocess.run(
            cmd,
            check=True,
            capture_output=True,
            text=True,
            env=env,
            **subprocess_kwargs(),
        )

    if cancel_event.is_set():
        raise ProcessingCancelled("Cancelled by user.")

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
        **subprocess_kwargs(),
    )
    while True:
        try:
            stdout, stderr = proc.communicate(timeout=0.1)
            break
        except subprocess.TimeoutExpired:
            if cancel_event.is_set():
                proc.terminate()
                try:
                    proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
                raise ProcessingCancelled("Cancelled by user.")

    if proc.returncode != 0:
        raise subprocess.CalledProcessError(proc.returncode, cmd, output=stdout, stderr=stderr)
    return subprocess.CompletedProcess(cmd, proc.returncode, stdout, stderr)


def _platform_dirs(base: Path) -> list[Path]:
    lib = base / "lib"
    if sys.platform == "win32":
        return [lib / "win", lib]
    if sys.platform == "darwin":
        arch = "mac-arm64" if platform.machine().lower() in ("arm64", "aarch64") else "mac-x64"
        return [lib / arch, lib / "mac", lib]
    return [lib / "linux", lib]


def _resolve_binary(name: str, install_hint: str) -> Path:
    exe = f"{name}.exe" if sys.platform == "win32" else name
    base = get_base_dir()
    for folder in _platform_dirs(base):
        candidate = folder / exe
        if candidate.is_file():
            return candidate

    which = shutil.which(name)
    if which:
        return Path(which)

    raise FileNotFoundError(f"{name} was not found. {install_hint}")


def get_ffmpeg_path() -> str:
    return str(_resolve_binary("ffmpeg", "Please install FFmpeg or place it in lib/."))


def get_deep_filter_path() -> Path:
    return _resolve_binary("deep-filter", "Please place deep-filter in lib/.")

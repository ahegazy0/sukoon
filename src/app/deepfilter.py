from __future__ import annotations

import logging
import threading
from pathlib import Path

try:
    from src.app.binaries import get_deep_filter_path, run_cancellable
except ImportError:
    from app.binaries import get_deep_filter_path, run_cancellable

log = logging.getLogger("sukoon")


def deep_filter(
    audio_path: str | Path,
    attenuation_limit: int = 20,
    output_dir: str | Path | None = None,
    cancel_event: threading.Event | None = None,
    threads: int | None = None,
) -> Path:
    audio_path = Path(audio_path).resolve()
    if not audio_path.is_file():
        raise FileNotFoundError(audio_path)

    df_path = get_deep_filter_path()
    out_dir = Path(output_dir).resolve() if output_dir is not None else audio_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        str(df_path),
        "-D",
        "--atten-lim-db", str(attenuation_limit),
        "-o", str(out_dir),
        str(audio_path),
    ]
    env_overrides = None
    if threads and threads > 0:
        t_str = str(threads)
        env_overrides = {
            "OMP_NUM_THREADS": t_str,
            "RAYON_NUM_THREADS": t_str,
            "MKL_NUM_THREADS": t_str,
        }

    log.info("Running deep-filter: %s", " ".join(cmd))
    res = run_cancellable(cmd, cancel_event=cancel_event, env_overrides=env_overrides)
    if res.stderr:
        log.info("deep-filter stderr: %s", res.stderr.strip())

    output_path = out_dir / audio_path.name
    if not output_path.is_file():
        raise FileNotFoundError(f"DeepFilter output not found: {output_path}")

    return output_path

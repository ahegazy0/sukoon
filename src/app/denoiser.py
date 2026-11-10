from __future__ import annotations

import math
import threading
from pathlib import Path
from typing import Callable

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfiltfilt

try:
    from src.app.binaries import ProcessingCancelled
    from src.app.deepfilter import deep_filter
except ImportError:
    from app.binaries import ProcessingCancelled
    from app.deepfilter import deep_filter

ProgressCallback = Callable[[float], None]


class DeNoiser:
    def __init__(self, highpass_hz: int = 70):
        self.highpass_hz = highpass_hz

    def _load_audio(self, audio_path: str | Path) -> tuple[np.ndarray, int]:
        audio_path = Path(audio_path)
        if not audio_path.is_file():
            raise FileNotFoundError(audio_path)

        data, sr = sf.read(str(audio_path), dtype="float32")
        if data.size == 0:
            raise ValueError("The audio file is empty.")
        if data.shape[0] < 32:
            raise ValueError("Audio is too short to process.")

        return data.astype(np.float32, copy=False), sr

    def _highpass(self, y: np.ndarray, sr: int) -> np.ndarray:
        sos = butter(
            4,
            self.highpass_hz,
            btype="highpass",
            fs=sr,
            output="sos",
        )
        return sosfiltfilt(sos, y, axis=0).astype(np.float32)

    def _resample(self, y: np.ndarray, orig_sr: int, target_sr: int = 48000) -> tuple[np.ndarray, int]:
        gcd = math.gcd(int(orig_sr), int(target_sr))
        up = target_sr // gcd
        down = orig_sr // gcd
        y_resampled = resample_poly(y, up, down, axis=0).astype(np.float32)
        return y_resampled, target_sr

    def _prevent_clipping(self, y: np.ndarray) -> np.ndarray:
        peak = float(np.max(np.abs(y)))
        if peak > 0.99:
            return (y * (0.99 / peak)).astype(np.float32)
        return y

    def _prepare_segment(self, y: np.ndarray, sr: int) -> np.ndarray:
        if self.highpass_hz > 0 and self.highpass_hz < sr / 2 and y.shape[0] > 15:
            y = self._highpass(y, sr)
        if sr != 48000:
            y, _ = self._resample(y, sr, target_sr=48000)
        return self._prevent_clipping(y)

    def _run_chunked(
        self,
        audio_path: Path,
        info: sf.SoundFile,
        attenuation_limit: int,
        work: Path,
        cancel_event: threading.Event | None,
        threads: int | None,
        on_progress: ProgressCallback | None,
        chunk_sec: float,
        overlap_sec: float,
    ) -> Path:
        sr = info.samplerate
        total_frames = info.frames
        channels = info.channels
        step = max(4800, int(chunk_sec * sr))
        pad = max(0, int(overlap_sec * sr))
        fade_len_target = min(int(0.25 * 48000), max(0, int(round(pad * 48000 / sr)) // 2))

        chunk_in_path = work / "chunk_filtered.wav"
        chunk_out_dir = work / "df_chunks"
        stitched_path = work / "cleaned_stitched.wav"

        starts = list(range(0, total_frames, step))
        num_chunks = len(starts)
        prev_tail: np.ndarray | None = None

        try:
            with sf.SoundFile(str(audio_path), mode="r") as src_f, sf.SoundFile(
                str(stitched_path), mode="w", samplerate=48000, channels=channels, subtype="PCM_16"
            ) as out_f:
                for idx, start in enumerate(starts):
                    if cancel_event is not None and cancel_event.is_set():
                        raise ProcessingCancelled("Cancelled by user.")

                    read_start = max(0, start - pad)
                    read_end = min(total_frames, start + step + pad)
                    src_f.seek(read_start)
                    seg = src_f.read(read_end - read_start, dtype="float32", always_2d=(channels > 1))

                    prepared = self._prepare_segment(seg, sr)
                    sf.write(str(chunk_in_path), prepared, 48000, subtype="PCM_16")

                    df_chunk_path = deep_filter(
                        chunk_in_path,
                        attenuation_limit=attenuation_limit,
                        output_dir=chunk_out_dir,
                        cancel_event=cancel_event,
                        threads=threads,
                    )
                    cleaned_seg, _ = sf.read(str(df_chunk_path), dtype="float32", always_2d=(channels > 1))

                    left_ctx = int(round((start - read_start) * 48000 / sr))
                    core_end_src = min(total_frames, start + step)
                    core_len = int(round((core_end_src - start) * 48000 / sr))

                    body = cleaned_seg[left_ctx : left_ctx + core_len]
                    is_last = idx == num_chunks - 1

                    if prev_tail is not None and len(prev_tail) > 0 and len(body) >= len(prev_tail):
                        n_fade = len(prev_tail)
                        t = np.linspace(0.0, math.pi, n_fade, endpoint=False, dtype=np.float32)
                        w = 0.5 * (1.0 - np.cos(t))
                        if body.ndim == 2:
                            w = w[:, None]
                        blended = (prev_tail * (1.0 - w) + body[:n_fade] * w).astype(np.float32)
                        out_f.write(blended)
                        out_f.write(body[n_fade:])
                    else:
                        out_f.write(body)

                    if not is_last and fade_len_target > 0:
                        tail_start = left_ctx + core_len
                        prev_tail = cleaned_seg[tail_start : tail_start + fade_len_target].copy()
                    else:
                        prev_tail = None

                    if on_progress is not None:
                        on_progress((idx + 1) / num_chunks)
        except Exception:
            if stitched_path.exists():
                stitched_path.unlink(missing_ok=True)
            raise

        return stitched_path

    def run(
        self,
        audio_path: str | Path,
        attenuation_limit: int = 20,
        work_dir: str | Path | None = None,
        cancel_event: threading.Event | None = None,
        threads: int | None = None,
        on_progress: ProgressCallback | None = None,
        chunk_sec: float = 30.0,
        overlap_sec: float = 1.0,
        chunk_threshold_sec: float = 60.0,
    ) -> Path:
        audio_path = Path(audio_path)
        work = Path(work_dir) if work_dir is not None else audio_path.parent
        work.mkdir(parents=True, exist_ok=True)

        info = sf.info(str(audio_path))
        if info.frames == 0:
            raise ValueError("The audio file is empty.")
        if info.frames < 32:
            raise ValueError("Audio is too short to process.")

        if info.frames > int(chunk_threshold_sec * info.samplerate):
            return self._run_chunked(
                audio_path=audio_path,
                info=info,
                attenuation_limit=attenuation_limit,
                work=work,
                cancel_event=cancel_event,
                threads=threads,
                on_progress=on_progress,
                chunk_sec=chunk_sec,
                overlap_sec=overlap_sec,
            )

        y, sr = self._load_audio(audio_path)
        y = self._prepare_segment(y, sr)

        filtered_path = work / "filtered_audio.wav"
        sf.write(str(filtered_path), y, 48000, subtype="PCM_16")

        out = deep_filter(
            filtered_path,
            attenuation_limit=attenuation_limit,
            output_dir=work / "df_out",
            cancel_event=cancel_event,
            threads=threads,
        )
        if on_progress is not None:
            on_progress(1.0)
        return out

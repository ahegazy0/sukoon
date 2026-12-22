# Sukoon (سُكون)

> *Free, offline-first AI audio & video noise reduction.*

[![Download for Windows](https://img.shields.io/badge/Download-Windows%20x64%20(.exe)-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/ahegazy0/sukoon/releases/latest/download/Sukoon-Setup-1.0.0-x64.exe)
[![Download for Linux](https://img.shields.io/badge/Download-Linux%20x64%20(.tar.gz)-FCC624?style=for-the-badge&logo=linux&logoColor=black)](https://github.com/ahegazy0/sukoon/releases/latest/download/Sukoon-Linux-x64.tar.gz)

Sukoon is a local, offline-first desktop application for cleaning noisy lectures, tutorials, podcasts, and videos. It removes background hum, fan buzz, and room noise on CPU while keeping speech natural and video in sync.

---

## Features

- **DeepFilterNet 0.5.6 (CPU-only):** Standalone Rust AI speech enhancement engine with **Gentle / Balanced / Strong** presets and a `0–100 dB` suppression slider.
- **Configurable High-Pass Filter:** 4th-order zero-phase Butterworth filter (`70 Hz` default, configurable `Off / 50 / 70 / 100 Hz` in Settings) to remove sub-bass rumble and mic handling noise.
- **Long-File Chunking:** Streaming overlap-add processing for long recordings (`> 60s`) with bounded RAM and temp storage.
- **Original vs. Cleaned A/B Preview:** Level-matched playback toggle to compare original and cleaned audio side by side.
- **Batch Queue & Reordering:** Queue multiple audio/video files, reorder (`Move Up` / `Move Down`), track per-file progress, and cancel mid-file safely.
- **Audio & Video Support:**
  - **Audio:** `.wav`, `.mp3`, `.flac`, `.m4a`, `.aac`, `.ogg`
  - **Video:** `.mp4`, `.mkv`, `.mov`, `.avi`, `.webm` (lossless `-c:v copy` remuxing with H.264 fallback)
- **Performance Controls:** `Eco`, `Balanced`, and `Performance` modes with optional CPU thread limits.
- **Bilingual & Themed UI:** English (LTR) & Arabic (RTL) with Dark (Graphite + Teal) and Light themes, built with PySide6 (Qt 6).
- **100% Local & Offline:** Your files never leave your device.

---

## Project Structure

```text
sukoon/
├── assets/                     # App icons, SVG icons, developer avatar
├── docs/
│   └── MACOS_BUILD.md          # macOS (.app / .dmg) build instructions
├── lib/                        # Bundled deep-filter binary
├── src/
│   ├── app/
│   │   ├── binaries.py         # Cross-platform binary resolver & cancellable runner
│   │   ├── deepfilter.py       # Subprocess wrapper for deep-filter CLI
│   │   ├── denoiser.py         # HPF, clipping guard, & overlap-add chunking
│   │   ├── media_queue.py      # Queue state machine & reordering
│   │   ├── pipeline.py         # End-to-end processing orchestrator
│   │   └── video.py            # FFmpeg audio extraction & video remuxing
│   └── ui/
│       ├── i18n.py             # English & Arabic (RTL) translations
│       ├── main.py             # PySide6 desktop application
│       ├── styles.py           # Dark & Light QSS palettes
│       ├── widgets.py          # Custom slider, progress ring, waveform, nav buttons
│       └── worker.py           # Background QThread batch worker
├── LICENSE                     # GNU General Public License v3.0
├── THIRD_PARTY_NOTICES.txt     # Third-party licenses & notices
├── pyproject.toml
└── README.md
```

---

## Running from Source

```bash
uv sync
uv run python src/ui/main.py
```

For macOS packaging instructions, see [docs/MACOS_BUILD.md](docs/MACOS_BUILD.md).

---

## Support

Sukoon is completely free and open source. If it saved you time, you can support the project here:

[![Support via PayPal](https://img.shields.io/badge/Support-Buy%20Me%20a%20Coffee%20(PayPal)-00457C?style=for-the-badge&logo=paypal&logoColor=white)](https://paypal.me/ahegazy0)

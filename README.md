# Sukoon (سُكون)

Free desktop app that removes noise from audio and video files. It runs on your CPU, works offline, and your files never leave your device.

[![Download for Windows](https://img.shields.io/badge/Download-Windows%20x64%20(.exe)-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/ahegazy0/sukoon/releases/latest/download/Sukoon-Setup-1.0.1-x64.exe) [![Download Linux AppImage](https://img.shields.io/badge/Download-Linux%20x64%20(.AppImage)-2EA44F?style=for-the-badge&logo=linux&logoColor=white)](https://github.com/ahegazy0/sukoon/releases/latest/download/Sukoon-x86_64.AppImage) [![Download Linux tar.gz](https://img.shields.io/badge/Download-Linux%20x64%20(.tar.gz)-FCC624?style=for-the-badge&logo=linux&logoColor=black)](https://github.com/ahegazy0/sukoon/releases/latest/download/Sukoon-Linux-x64.tar.gz)

[![License](https://img.shields.io/badge/license-GPL--3.0-0F766E?style=flat-square)](LICENSE) [![Website](https://img.shields.io/badge/website-visit-0F766E?style=flat-square&logo=github)](https://ahegazy0.github.io/sukoon/)

Sukoon is made for noisy lectures, tutorials, podcasts, and videos. It reduces background hum, fan buzz, and room noise, while trying to keep speech natural and video in sync.

<p align="center">
<img src="website/assets/images/sukoon_hero_showcase.png" alt="Sukoon app" width="100%">
</p>

## Hear the difference

Play the original first, then the cleaned one. Turn your sound on 🔊

| Sample | Before | After |
|--------|:------:|:-----:|
| English | [![Original](https://img.shields.io/badge/%E2%96%B6-Original-6B7280?style=for-the-badge)](website/assets/samples/english-original.mp4) | [![Cleaned](https://img.shields.io/badge/%E2%96%B6-Cleaned-0F766E?style=for-the-badge)](website/assets/samples/english-cleaned.mp4) |
| Arabic | [![Original](https://img.shields.io/badge/%E2%96%B6-Original-6B7280?style=for-the-badge)](website/assets/samples/arabic-original.mp4) | [![Cleaned](https://img.shields.io/badge/%E2%96%B6-Cleaned-0F766E?style=for-the-badge)](website/assets/samples/arabic-cleaned.mp4) |

## Screenshots

| English | Arabic |
|:-------:|:------:|
| ![Sukoon in English](website/assets/images/sukoon_en_dark_mockup.png) | ![Sukoon in Arabic](website/assets/images/sukoon_ar_dark_mockup.png) |

## Features

- **AI noise reduction** using [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) 0.5.6, with Gentle, Balanced, and Strong presets and a 0-100 dB suppression slider.
- **High-pass filter** to cut low rumble and mic handling noise (Off, 50, 70, or 100 Hz. Default is 70 Hz).
- **A/B preview** to compare the original and cleaned audio at the same volume level.
- **Batch queue** where you can reorder files, follow the progress of each one, and cancel safely.
- **Long recordings** are processed in chunks, so memory and temporary storage stay limited.
- **Performance modes** (Eco, Balanced, Performance) with an optional CPU thread limit.
- **English and Arabic** interface with right-to-left support, in dark and light themes.

## Linux Installation

**Option A — AppImage (recommended, works on Ubuntu 22.04+, Debian, Kali, Mint, Fedora, Arch):**

```bash
chmod +x Sukoon-x86_64.AppImage
./Sukoon-x86_64.AppImage
```

**Option B — Portable `.tar.gz`:**

> Extract inside a Linux folder (`~/` or `~/Downloads`), not a Windows NTFS/exFAT drive, so library symlinks stay intact.

```bash
tar -xzf Sukoon-Linux-x64.tar.gz
./Sukoon/Sukoon
```

**If a minimal distro is missing FUSE or Qt/audio runtime libraries:**

- **Ubuntu / Debian / Kali / Linux Mint:**
  ```bash
  sudo apt update && sudo apt install -y libxcb-cursor0 libpulse0 libegl1 libva2
  # For AppImage on Ubuntu 24.04+ (if libfuse2 is missing), run:
  ./Sukoon-x86_64.AppImage --appimage-extract-and-run
  ```
- **Fedora:**
  ```bash
  sudo dnf install -y fuse fuse-libs xcb-util-cursor pulseaudio-libs mesa-libEGL libva
  ```
- **Arch / Manjaro / EndeavourOS:**
  ```bash
  sudo pacman -S --needed fuse2 xcb-util-cursor libpulse libegl libva
  ```

## Supported formats

| Type  | Formats |
|-------|---------|
| Audio | `.wav` `.mp3` `.flac` `.m4a` `.aac` `.ogg` |
| Video | `.mp4` `.mkv` `.mov` `.avi` `.webm` |

For video, the picture is copied without re-encoding, so there is no quality loss. If that is not possible, Sukoon falls back to H.264.

## Run from source

You need [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/ahegazy0/sukoon.git
cd sukoon
uv sync
uv run python src/ui/main.py
```

To build the app for macOS, see [docs/MACOS_BUILD.md](docs/MACOS_BUILD.md).

## License

Copyright (C) 2026 Abdulrahman Hegazy, licensed GPL-3.0-or-later.

Sukoon is released under the [GNU General Public License v3.0](LICENSE). Licenses for third-party components are listed in [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt).

## ☕ Support Sukoon

<div align="center">

**Sukoon is free and open source.**<br>
If it saved you time, you can buy me a coffee.

<a href="https://paypal.me/ahegazy0">
  <img src="https://img.shields.io/badge/Buy%20me%20a%20coffee-PayPal-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="Support Sukoon via PayPal" height="50">
</a>

</div>

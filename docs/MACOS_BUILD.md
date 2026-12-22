# Building Sukoon for macOS (.app / .dmg)

Build macOS releases **on macOS** (Apple Silicon `arm64` or Intel `x64`).

---

## 1. Prerequisites

- **macOS 12+**
- **Python 3.10+**
- **uv**:
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```

---

## 2. Download macOS Binaries

Place the architecture-matched binaries inside:
- Apple Silicon (`arm64`): `lib/mac-arm64/`
- Intel (`x64`): `lib/mac-x64/`

1. **`deep-filter` (v0.5.6)** from https://github.com/Rikorose/DeepFilterNet/releases
   - Apple Silicon: `deep-filter-0.5.6-aarch64-apple-darwin` -> `lib/mac-arm64/deep-filter`
   - Intel: `deep-filter-0.5.6-x86_64-apple-darwin` -> `lib/mac-x64/deep-filter`
2. **`ffmpeg`** (static build):
   - Apple Silicon: https://ffmpeg.martin-riedl.de/ (or https://www.osxexperts.net/) -> `lib/mac-arm64/ffmpeg`
   - Intel: https://evermeet.cx/ffmpeg/ (or Martin Riedl) -> `lib/mac-x64/ffmpeg`
3. Make executable and clear quarantine:
   ```bash
   chmod +x lib/mac-*/deep-filter lib/mac-*/ffmpeg
   xattr -dr com.apple.quarantine lib/
   ```

---

## 3. Build `.app` Bundle with PyInstaller

For Apple Silicon (`arm64`):
```bash
uv sync
uv run pyinstaller \
  --noconfirm \
  --clean \
  --windowed \
  --name Sukoon \
  --icon assets/icon.png \
  --add-data "assets:assets" \
  --add-data "lib/mac-arm64:lib/mac-arm64" \
  --add-data "LICENSE:." \
  --add-data "THIRD_PARTY_NOTICES.txt:." \
  src/ui/main.py
```

*(For Intel `x64`, replace `mac-arm64` with `mac-x64`.)*

---

## 4. Package as `.dmg` or `.zip`

```bash
hdiutil create -volname "Sukoon" -srcfolder dist/Sukoon.app -ov -format UDZO dist/Sukoon-1.0.0-macOS-arm64.dmg
```

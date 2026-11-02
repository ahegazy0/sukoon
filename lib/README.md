# Local Binaries (`lib/`)

This folder is a template for platform binaries used when running from source or packaging releases. Binaries are not committed to keep the repository lightweight.

## Structure

```text
lib/
├── linux/
│   ├── deep-filter
│   └── ffmpeg
├── win/
│   ├── deep-filter.exe
│   └── ffmpeg.exe
├── mac-arm64/
│   ├── deep-filter
│   └── ffmpeg
└── mac-x64/
    ├── deep-filter
    └── ffmpeg
```

## Where to Download

- **`deep-filter` (`v0.5.6`)**: https://github.com/Rikorose/DeepFilterNet/releases
- **`ffmpeg` (static builds)**:
  - **Windows:** https://www.gyan.dev/ffmpeg/builds/ or https://github.com/BtbN/FFmpeg-Builds/releases
  - **Linux:** https://johnvansickle.com/ffmpeg/ or https://github.com/BtbN/FFmpeg-Builds/releases
  - **macOS:** https://ffmpeg.martin-riedl.de/ (ARM64 & Intel) or https://evermeet.cx/ffmpeg/ (Intel)

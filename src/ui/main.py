from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from PySide6.QtCore import QSettings, QSize, Qt, QTimer, QUrl
from PySide6.QtGui import QColor, QDesktopServices, QDragEnterEvent, QDropEvent, QIcon, QPalette
from PySide6.QtMultimedia import QAudioOutput, QMediaDevices, QMediaPlayer
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

_here = Path(__file__).resolve().parent
_src_dir = _here.parent
_root_dir = _src_dir.parent
for _p in (str(_root_dir), str(_src_dir)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from src.app import APP_VERSION
    from src.app.binaries import get_base_dir, subprocess_kwargs
    from src.app.media_queue import (
        AUDIO_EXTS,
        VIDEO_EXTS,
        FileStatus,
        MediaKind,
        MediaQueue,
        QueueItem,
    )
    from src.app.pipeline import Stage, check_environment, setup_logging
    from src.app.updater import UpdateResult
    from src.ui.i18n import tr
    from src.ui.styles import PALETTES, STYLESHEET, build_stylesheet
    from src.ui.widgets import (
        AttenuationSlider,
        CircularProgress,
        SidebarButton,
        WaveformWidget,
        rounded_pixmap,
    )
    from src.ui.worker import BatchWorker, UpdateCheckWorker
except ImportError:
    from app import APP_VERSION
    from app.binaries import get_base_dir, subprocess_kwargs
    from app.media_queue import (
        AUDIO_EXTS,
        VIDEO_EXTS,
        FileStatus,
        MediaKind,
        MediaQueue,
        QueueItem,
    )
    from app.pipeline import Stage, check_environment, setup_logging
    from app.updater import UpdateResult
    from ui.i18n import tr
    from ui.styles import PALETTES, STYLESHEET, build_stylesheet
    from ui.widgets import (
        AttenuationSlider,
        CircularProgress,
        SidebarButton,
        WaveformWidget,
        rounded_pixmap,
    )
    from ui.worker import BatchWorker, UpdateCheckWorker

SOCIAL_LINKS = [
    ("github", "link_github", "https://github.com/ahegazy0"),
    ("linkedin", "link_linkedin", "https://www.linkedin.com/in/abdulrahman-hegazy0"),
    ("facebook", "link_facebook", "https://www.facebook.com/abdulrahman.hegazy.3301"),
]


def _assets_dir() -> Path:
    return get_base_dir() / "assets"


def _icon(name: str) -> QIcon:
    return QIcon(str(_assets_dir() / "icons" / f"{name}.svg"))


def _format_size(num_bytes: int) -> str:
    mb = num_bytes / (1024 * 1024)
    if mb >= 1.0:
        return f"{mb:.1f} MB"
    return f"{max(1, num_bytes // 1024)} KB"


def _format_duration(path: Path) -> str:
    try:
        info = sf.info(str(path))
        total = int(info.duration)
        hrs, rem = divmod(total, 3600)
        mins, secs = divmod(rem, 60)
        return f"{hrs:02d}:{mins:02d}:{secs:02d}"
    except Exception:
        return ""


def _open_in_file_manager(path: Path) -> None:
    folder = path.parent if path.is_file() else path
    if sys.platform == "win32":
        if path.is_file():
            subprocess.Popen(["explorer", "/select,", str(path)], **subprocess_kwargs())
        else:
            subprocess.Popen(["explorer", str(folder)], **subprocess_kwargs())
    elif sys.platform == "darwin":
        subprocess.Popen(["open", "-R", str(path)] if path.is_file() else ["open", str(folder)])
    else:
        subprocess.Popen(["xdg-open", str(folder)])


class QueueRow(QFrame):
    def __init__(
        self,
        item: QueueItem,
        lang: str,
        on_remove,
        on_open,
        on_move_up,
        on_move_down,
        is_first: bool = False,
        is_last: bool = False,
    ) -> None:
        super().__init__()
        self.setObjectName("QueueRow")
        self.item = item
        self._is_first = is_first
        self._is_last = is_last

        lay = QHBoxLayout(self)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(8)

        kind_lbl = QLabel()
        kind_lbl.setPixmap(_icon("audio" if item.kind is MediaKind.AUDIO else "video").pixmap(QSize(16, 16)))

        info_col = QVBoxLayout()
        info_col.setSpacing(1)
        top_row = QHBoxLayout()
        top_row.setSpacing(6)
        name_lbl = QLabel(item.name)
        name_lbl.setStyleSheet("font-weight: 600;")
        type_lbl = QLabel(item.type_label)
        type_lbl.setObjectName("TypePill")
        top_row.addWidget(name_lbl)
        top_row.addWidget(type_lbl)
        top_row.addStretch()

        self.msg_lbl = QLabel()
        self.msg_lbl.setObjectName("MutedText")
        info_col.addLayout(top_row)
        info_col.addWidget(self.msg_lbl)

        self.badge = QLabel()
        self.badge.setObjectName("StatusBadge")

        self.up_btn = QPushButton()
        self.up_btn.setObjectName("GhostIconBtn")
        self.up_btn.setIcon(_icon("arrow-up"))
        self.up_btn.setCursor(Qt.PointingHandCursor)
        self.up_btn.clicked.connect(lambda: on_move_up(item.id))

        self.down_btn = QPushButton()
        self.down_btn.setObjectName("GhostIconBtn")
        self.down_btn.setIcon(_icon("arrow-down"))
        self.down_btn.setCursor(Qt.PointingHandCursor)
        self.down_btn.clicked.connect(lambda: on_move_down(item.id))

        self.open_btn = QPushButton()
        self.open_btn.setObjectName("GhostIconBtn")
        self.open_btn.setIcon(_icon("folder"))
        self.open_btn.setCursor(Qt.PointingHandCursor)
        self.open_btn.clicked.connect(lambda: on_open(item))

        self.remove_btn = QPushButton()
        self.remove_btn.setObjectName("GhostIconBtn")
        self.remove_btn.setIcon(_icon("trash"))
        self.remove_btn.setCursor(Qt.PointingHandCursor)
        self.remove_btn.clicked.connect(lambda: on_remove(item.id))

        lay.addWidget(kind_lbl)
        lay.addLayout(info_col, stretch=1)
        lay.addWidget(self.badge)
        lay.addWidget(self.up_btn)
        lay.addWidget(self.down_btn)
        lay.addWidget(self.open_btn)
        lay.addWidget(self.remove_btn)
        self.refresh(lang)

    def refresh(self, lang: str) -> None:
        self.badge.setText(tr(lang, f"file_{self.item.status.value}"))
        self.badge.setProperty("status", self.item.status.value)
        self.badge.style().unpolish(self.badge)
        self.badge.style().polish(self.badge)

        not_proc = self.item.status is not FileStatus.PROCESSING
        self.up_btn.setToolTip(tr(lang, "move_up"))
        self.down_btn.setToolTip(tr(lang, "move_down"))
        self.up_btn.setVisible(not_proc)
        self.down_btn.setVisible(not_proc)
        self.up_btn.setEnabled(not_proc and not self._is_first)
        self.down_btn.setEnabled(not_proc and not self._is_last)

        self.open_btn.setToolTip(tr(lang, "open_folder"))
        self.remove_btn.setToolTip(tr(lang, "remove_item"))
        self.open_btn.setVisible(self.item.status is FileStatus.DONE and self.item.output is not None)
        self.remove_btn.setVisible(not_proc)

        if self.item.message:
            self.msg_lbl.setText(self.item.message)
            self.msg_lbl.setVisible(True)
        else:
            self.msg_lbl.setVisible(False)


class DropZoneCard(QFrame):
    def __init__(self, on_files, on_browse, on_clear, on_start, on_remove, on_open, on_move_up, on_move_down) -> None:
        super().__init__()
        self.setObjectName("DropZone")
        self.setAcceptDrops(True)
        self._on_files = on_files
        self._on_remove = on_remove
        self._on_open = on_open
        self._on_move_up = on_move_up
        self._on_move_down = on_move_down
        self._rows: dict[int, QueueRow] = {}

        self.stack = QStackedWidget()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(self.stack)

        # State 0: Empty Drop Prompt + Decorative Waveform
        empty_w = QWidget()
        e_outer = QHBoxLayout(empty_w)
        e_outer.setContentsMargins(24, 20, 24, 20)
        e_outer.setSpacing(24)

        prompt_col = QVBoxLayout()
        prompt_col.setSpacing(6)
        prompt_col.setAlignment(Qt.AlignCenter)

        icon_lbl = QLabel()
        icon_lbl.setPixmap(_icon("file-audio").pixmap(QSize(34, 34)))
        icon_lbl.setAlignment(Qt.AlignCenter)

        self.title_lbl = QLabel()
        self.title_lbl.setAlignment(Qt.AlignCenter)
        self.title_lbl.setStyleSheet("font-size: 16px; font-weight: 600;")

        self.sub_lbl = QLabel()
        self.sub_lbl.setObjectName("MutedText")
        self.sub_lbl.setAlignment(Qt.AlignCenter)

        self.formats_lbl = QLabel()
        self.formats_lbl.setObjectName("MutedText")
        self.formats_lbl.setAlignment(Qt.AlignCenter)
        self.formats_lbl.setWordWrap(True)

        self.browse_btn = QPushButton()
        self.browse_btn.setIcon(_icon("folder"))
        self.browse_btn.setMinimumHeight(42)
        self.browse_btn.setCursor(Qt.PointingHandCursor)
        self.browse_btn.clicked.connect(on_browse)

        prompt_col.addWidget(icon_lbl)
        prompt_col.addWidget(self.title_lbl)
        prompt_col.addWidget(self.sub_lbl)
        prompt_col.addWidget(self.formats_lbl)
        prompt_col.addSpacing(4)
        prompt_col.addWidget(self.browse_btn, alignment=Qt.AlignCenter)

        self.wave = WaveformWidget()
        self.wave.setFixedWidth(250)
        self.wave.setMinimumHeight(96)

        e_outer.addLayout(prompt_col, stretch=1)
        e_outer.addWidget(self.wave)

        # State 1: Queue View (track every file, status, remove, add, start)
        queue_w = QWidget()
        q_lay = QVBoxLayout(queue_w)
        q_lay.setContentsMargins(18, 14, 18, 14)
        q_lay.setSpacing(10)

        q_hdr = QHBoxLayout()
        q_hdr.setSpacing(8)
        self.queue_title_lbl = QLabel()
        self.queue_title_lbl.setObjectName("CardTitle")

        self.add_more_btn = QPushButton()
        self.add_more_btn.setIcon(_icon("folder"))
        self.add_more_btn.setCursor(Qt.PointingHandCursor)
        self.add_more_btn.clicked.connect(on_browse)

        self.clear_btn = QPushButton()
        self.clear_btn.setIcon(_icon("x"))
        self.clear_btn.setCursor(Qt.PointingHandCursor)
        self.clear_btn.clicked.connect(on_clear)

        self.start_btn = QPushButton()
        self.start_btn.setObjectName("TealBtn")
        self.start_btn.setCursor(Qt.PointingHandCursor)
        self.start_btn.clicked.connect(on_start)

        q_hdr.addWidget(self.queue_title_lbl)
        q_hdr.addStretch()
        q_hdr.addWidget(self.add_more_btn)
        q_hdr.addWidget(self.clear_btn)
        q_hdr.addWidget(self.start_btn)
        q_lay.addLayout(q_hdr)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setMinimumHeight(110)
        self.scroll.setMaximumHeight(165)
        scroll_inner = QWidget()
        self.rows_layout = QVBoxLayout(scroll_inner)
        self.rows_layout.setContentsMargins(0, 0, 0, 0)
        self.rows_layout.setSpacing(6)
        self.rows_layout.addStretch()
        self.scroll.setWidget(scroll_inner)
        q_lay.addWidget(self.scroll)

        self.stack.addWidget(empty_w)
        self.stack.addWidget(queue_w)

    def sync_queue(self, items: list[QueueItem], lang: str) -> None:
        if not items:
            self.stack.setCurrentIndex(0)
            for row in self._rows.values():
                row.setParent(None)
                row.deleteLater()
            self._rows.clear()
            return

        self.stack.setCurrentIndex(1)
        self.queue_title_lbl.setText(tr(lang, "queue_title", count=len(items)))

        for row in self._rows.values():
            row.setParent(None)
            row.deleteLater()
        self._rows.clear()

        last_idx = len(items) - 1
        for idx, item in enumerate(items):
            row = QueueRow(
                item,
                lang,
                self._on_remove,
                self._on_open,
                self._on_move_up,
                self._on_move_down,
                is_first=(idx == 0),
                is_last=(idx == last_idx),
            )
            self.rows_layout.insertWidget(self.rows_layout.count() - 1, row)
            self._rows[item.id] = row

    def refresh_row(self, item_id: int, lang: str) -> None:
        if item_id in self._rows:
            self._rows[item_id].refresh(lang)

    def _set_drag(self, active: bool) -> None:
        self.setProperty("dragActive", active)
        self.style().unpolish(self)
        self.style().polish(self)

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if event.mimeData().hasUrls():
            self._set_drag(True)
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragLeaveEvent(self, event) -> None:
        self._set_drag(False)
        super().dragLeaveEvent(event)

    def dropEvent(self, event: QDropEvent) -> None:
        self._set_drag(False)
        paths = [u.toLocalFile() for u in event.mimeData().urls() if u.isLocalFile()]
        if paths:
            self._on_files(paths)
        event.acceptProposedAction()


class SukoonWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self._settings = QSettings("Sukoon", "Sukoon")
        self.lang = str(self._settings.value("lang", "en"))
        if self.lang not in ("en", "ar"):
            self.lang = "en"
        self.theme = str(self._settings.value("theme", "dark"))
        if self.theme not in ("dark", "light"):
            self.theme = "dark"
        self.queue = MediaQueue()
        saved_out = str(self._settings.value("output_dir", ""))
        self.output_dir: Path | None = Path(saved_out) if saved_out else None
        self.performance_mode = str(self._settings.value("performance_mode", "balanced"))
        if self.performance_mode not in ("eco", "balanced", "performance"):
            self.performance_mode = "balanced"
        self.cpu_threads = int(self._settings.value("cpu_threads", 0))
        self.highpass_hz = int(self._settings.value("highpass_hz", 70))
        self.worker: BatchWorker | None = None
        self._update_worker: UpdateCheckWorker | None = None
        self._update_status_key: str = ""
        self._last_source: Path | None = None
        self._last_output: Path | None = None
        self._preview_mode = "cleaned"
        self._preview_volumes: dict[str, float] = {"original": 0.9, "cleaned": 0.9}
        self._pending_seek_ms: int | None = None
        self._total_in_batch = 0
        self._current_index = 0

        self._audio_out = QAudioOutput(QMediaDevices.defaultAudioOutput(), self)
        self._player = QMediaPlayer(self)
        self._player.setAudioOutput(self._audio_out)
        self._player.playbackStateChanged.connect(self._on_playback_state)
        self._player.mediaStatusChanged.connect(self._on_media_status)
        self._player.errorOccurred.connect(self._on_player_error)

        self.setMinimumSize(1020, 780)
        self.resize(1120, 860)
        app_icon = _assets_dir() / "icon.png"
        if app_icon.is_file():
            self.setWindowIcon(QIcon(str(app_icon)))

        root = QWidget()
        root.setObjectName("Root")
        self.setCentralWidget(root)

        shell = QHBoxLayout(root)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)

        shell.addWidget(self._build_sidebar())

        right_col = QVBoxLayout()
        right_col.setContentsMargins(0, 0, 0, 0)
        right_col.setSpacing(0)
        right_col.addWidget(self._build_header())

        self.pages = QStackedWidget()
        self.pages.addWidget(self._build_home_page())
        self.pages.addWidget(self._build_settings_page())
        self.pages.addWidget(self._build_about_page())
        right_col.addWidget(self.pages, stretch=1)
        shell.addLayout(right_col, stretch=1)

        self._switch_page(0)
        self._apply_theme()
        self._apply_language()
        self._refresh_state()
        self._check_env()
        QTimer.singleShot(1500, lambda: self._start_update_check(manual=False))

    def _build_sidebar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("Sidebar")
        bar.setFixedWidth(124)
        lay = QVBoxLayout(bar)
        lay.setContentsMargins(10, 16, 10, 16)
        lay.setSpacing(8)

        brand = QLabel()
        brand.setPixmap(_icon("brand").pixmap(QSize(32, 32)))
        brand.setAlignment(Qt.AlignCenter)
        lay.addWidget(brand, alignment=Qt.AlignHCenter)
        lay.addSpacing(12)

        self.nav_home = SidebarButton(_icon("home"))
        self.nav_settings = SidebarButton(_icon("settings"))
        self.nav_about = SidebarButton(_icon("info"))

        self.nav_home.clicked.connect(lambda: self._switch_page(0))
        self.nav_settings.clicked.connect(lambda: self._switch_page(1))
        self.nav_about.clicked.connect(lambda: self._switch_page(2))

        lay.addWidget(self.nav_home, alignment=Qt.AlignHCenter)
        lay.addWidget(self.nav_settings, alignment=Qt.AlignHCenter)
        lay.addWidget(self.nav_about, alignment=Qt.AlignHCenter)
        lay.addStretch()

        self.sidebar_ver_lbl = QLabel()
        self.sidebar_ver_lbl.setObjectName("FooterText")
        self.sidebar_ver_lbl.setAlignment(Qt.AlignCenter)
        lay.addWidget(self.sidebar_ver_lbl, alignment=Qt.AlignHCenter)
        return bar

    def _build_header(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("HeaderBar")
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(24, 14, 24, 14)
        lay.setSpacing(12)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        self.title_lbl = QLabel()
        self.title_lbl.setObjectName("AppTitle")
        self.subtitle_lbl = QLabel()
        self.subtitle_lbl.setObjectName("AppSubtitle")
        title_col.addWidget(self.title_lbl)
        title_col.addWidget(self.subtitle_lbl)

        self.theme_btn = QPushButton()
        self.theme_btn.setObjectName("GhostIconBtn")
        self.theme_btn.setIcon(_icon("sun"))
        self.theme_btn.setCursor(Qt.PointingHandCursor)
        self.theme_btn.clicked.connect(self._toggle_theme)

        self.lang_btn = QPushButton()
        self.lang_btn.setIcon(_icon("globe"))
        self.lang_btn.setCursor(Qt.PointingHandCursor)
        self.lang_btn.clicked.connect(self._toggle_language)

        self.header_settings_btn = QPushButton()
        self.header_settings_btn.setObjectName("GhostIconBtn")
        self.header_settings_btn.setIcon(_icon("settings"))
        self.header_settings_btn.setCursor(Qt.PointingHandCursor)
        self.header_settings_btn.clicked.connect(lambda: self._switch_page(1))

        lay.addLayout(title_col)
        lay.addStretch()
        lay.addWidget(self.theme_btn)
        lay.addWidget(self.lang_btn)
        lay.addWidget(self.header_settings_btn)
        return bar

    def _build_home_page(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        page = QWidget()
        page.setObjectName("ScrollPage")
        lay = QVBoxLayout(page)
        lay.setContentsMargins(24, 18, 24, 18)
        lay.setSpacing(16)

        self.drop_card = DropZoneCard(
            self._add_files,
            self._browse_files,
            self._clear_files,
            self._start_processing,
            self._remove_item,
            self._open_item_folder,
            self._move_item_up,
            self._move_item_down,
        )
        lay.addWidget(self.drop_card)

        mid = QHBoxLayout()
        mid.setSpacing(16)

        # Left: Processing Settings Card (Slider 0-100 + Output Format + Output Folder)
        settings_card = QFrame()
        settings_card.setObjectName("Card")
        s_lay = QVBoxLayout(settings_card)
        s_lay.setContentsMargins(20, 16, 20, 16)
        s_lay.setSpacing(12)

        s_hdr = QHBoxLayout()
        s_hdr.setSpacing(8)
        s_icon = QLabel()
        s_icon.setPixmap(_icon("sliders").pixmap(QSize(18, 18)))
        self.settings_card_title = QLabel()
        self.settings_card_title.setObjectName("CardTitle")
        s_hdr.addWidget(s_icon)
        s_hdr.addWidget(self.settings_card_title)
        s_hdr.addStretch()
        s_lay.addLayout(s_hdr)

        # Suppression Level 0..100 Slider (default 20)
        sup_hdr = QHBoxLayout()
        self.sup_lbl = QLabel()
        self.sup_lbl.setObjectName("SettingTitle")
        self.sup_val_lbl = QLabel()
        sup_hdr.addWidget(self.sup_lbl)
        sup_hdr.addStretch()
        sup_hdr.addWidget(self.sup_val_lbl)
        s_lay.addLayout(sup_hdr)

        saved_sup = int(self._settings.value("suppression", 20))
        self.sup_slider = AttenuationSlider(initial=saved_sup)
        self.sup_slider.valueChanged.connect(self._on_suppression_changed)
        s_lay.addWidget(self.sup_slider)

        presets_row = QHBoxLayout()
        presets_row.setSpacing(8)
        self.preset_btns: dict[int, tuple[QPushButton, str]] = {}
        for val, key in ((15, "preset_gentle"), (25, "preset_balanced"), (45, "preset_strong")):
            btn = QPushButton()
            btn.setObjectName("PresetBtn")
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _=False, v=val: self.sup_slider.setValue(v))
            presets_row.addWidget(btn)
            self.preset_btns[val] = (btn, key)
        presets_row.addStretch()
        s_lay.addLayout(presets_row)

        self.sup_hint_lbl = QLabel()
        self.sup_hint_lbl.setWordWrap(True)
        s_lay.addWidget(self.sup_hint_lbl)

        # Output Folder
        out_row = QHBoxLayout()
        out_txt = QVBoxLayout()
        out_txt.setSpacing(2)
        self.out_title = QLabel()
        self.out_title.setObjectName("SettingTitle")
        self.out_desc = QLabel()
        self.out_desc.setObjectName("MutedText")
        out_txt.addWidget(self.out_title)
        out_txt.addWidget(self.out_desc)

        out_picker = QHBoxLayout()
        out_picker.setSpacing(6)
        self.out_path_edit = QLineEdit()
        self.out_path_edit.setReadOnly(True)
        self.out_path_edit.setMinimumWidth(220)
        self.out_browse_btn = QPushButton()
        self.out_browse_btn.setObjectName("IconBtn")
        self.out_browse_btn.setIcon(_icon("folder"))
        self.out_browse_btn.setCursor(Qt.PointingHandCursor)
        self.out_browse_btn.clicked.connect(self._choose_output_dir)
        out_picker.addWidget(self.out_path_edit)
        out_picker.addWidget(self.out_browse_btn)

        out_row.addLayout(out_txt, stretch=1)
        out_row.addLayout(out_picker)
        s_lay.addLayout(out_row)

        # Right: Processing / Status Card
        proc_card = QFrame()
        proc_card.setObjectName("Card")
        proc_card.setMinimumHeight(300)
        p_lay = QVBoxLayout(proc_card)
        p_lay.setContentsMargins(20, 18, 20, 18)
        p_lay.setSpacing(10)

        self.ring = CircularProgress()
        self.proc_title_lbl = QLabel()
        self.proc_title_lbl.setStyleSheet("font-size: 16px; font-weight: 600;")
        self.proc_title_lbl.setAlignment(Qt.AlignCenter)
        self.proc_title_lbl.setWordWrap(True)

        self.proc_sub_lbl = QLabel()
        self.proc_sub_lbl.setObjectName("MutedText")
        self.proc_sub_lbl.setAlignment(Qt.AlignCenter)
        self.proc_sub_lbl.setWordWrap(True)

        self.proc_wave = WaveformWidget()
        self.proc_wave.setFixedHeight(32)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)

        self.cancel_btn = QPushButton()
        self.cancel_btn.setIcon(_icon("x"))
        self.cancel_btn.setCursor(Qt.PointingHandCursor)
        self.cancel_btn.clicked.connect(self._cancel_processing)

        p_lay.addStretch()
        p_lay.addWidget(self.ring, alignment=Qt.AlignHCenter)
        p_lay.addWidget(self.proc_title_lbl)
        p_lay.addWidget(self.proc_sub_lbl)
        p_lay.addWidget(self.proc_wave)
        p_lay.addWidget(self.progress_bar)
        p_lay.addSpacing(2)
        p_lay.addWidget(self.cancel_btn, alignment=Qt.AlignHCenter)
        p_lay.addStretch()

        mid.addWidget(settings_card, stretch=3)
        mid.addWidget(proc_card, stretch=2)
        lay.addLayout(mid)

        # Bottom: Completed Card (2-row layout so long filenames & buttons never widen the window)
        self.completed_card = QFrame()
        self.completed_card.setObjectName("CompletedCard")
        c_outer = QVBoxLayout(self.completed_card)
        c_outer.setContentsMargins(20, 14, 20, 14)
        c_outer.setSpacing(10)

        c_top = QHBoxLayout()
        c_top.setSpacing(14)

        self.done_icon_wrap = QFrame()
        self.done_icon_wrap.setObjectName("CompletedIconWrap")
        self.done_icon_wrap.setFixedSize(44, 44)
        dw_lay = QVBoxLayout(self.done_icon_wrap)
        dw_lay.setContentsMargins(0, 0, 0, 0)
        dw_lay.setAlignment(Qt.AlignCenter)
        done_icon = QLabel()
        done_icon.setPixmap(_icon("check").pixmap(QSize(22, 22)))
        dw_lay.addWidget(done_icon)

        done_info = QVBoxLayout()
        done_info.setSpacing(2)
        self.done_title_lbl = QLabel()
        self.done_title_lbl.setStyleSheet("font-size: 15px; font-weight: 700;")
        self.done_sub_lbl = QLabel()
        self.done_sub_lbl.setObjectName("MutedText")

        file_meta_row = QHBoxLayout()
        file_meta_row.setSpacing(8)
        mini_icon = QLabel()
        mini_icon.setPixmap(_icon("audio").pixmap(QSize(15, 15)))
        self.done_file_lbl = QLabel()
        self.done_file_lbl.setStyleSheet("font-weight: 600;")
        self.done_file_lbl.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.done_meta_lbl = QLabel()
        self.done_meta_lbl.setObjectName("MutedText")
        file_meta_row.addWidget(mini_icon)
        file_meta_row.addWidget(self.done_file_lbl, stretch=1)
        file_meta_row.addWidget(self.done_meta_lbl)

        done_info.addWidget(self.done_title_lbl)
        done_info.addWidget(self.done_sub_lbl)
        done_info.addLayout(file_meta_row)

        c_top.addWidget(self.done_icon_wrap)
        c_top.addLayout(done_info, stretch=1)

        c_actions = QHBoxLayout()
        c_actions.setSpacing(8)

        self.preview_orig_btn = QPushButton()
        self.preview_orig_btn.setObjectName("PresetBtn")
        self.preview_orig_btn.setCursor(Qt.PointingHandCursor)
        self.preview_orig_btn.clicked.connect(lambda: self._set_preview_mode("original"))

        self.preview_clean_btn = QPushButton()
        self.preview_clean_btn.setObjectName("PresetBtn")
        self.preview_clean_btn.setCursor(Qt.PointingHandCursor)
        self.preview_clean_btn.clicked.connect(lambda: self._set_preview_mode("cleaned"))

        self.play_btn = QPushButton()
        self.play_btn.setObjectName("TealBtn")
        self.play_btn.setIcon(_icon("play"))
        self.play_btn.setCursor(Qt.PointingHandCursor)
        self.play_btn.clicked.connect(self._toggle_play)

        self.open_folder_btn = QPushButton()
        self.open_folder_btn.setIcon(_icon("folder"))
        self.open_folder_btn.setCursor(Qt.PointingHandCursor)
        self.open_folder_btn.clicked.connect(self._open_completed_folder)

        self.another_btn = QPushButton()
        self.another_btn.setIcon(_icon("refresh"))
        self.another_btn.setCursor(Qt.PointingHandCursor)
        self.another_btn.clicked.connect(self._reset_for_another)

        c_actions.addWidget(self.preview_orig_btn)
        c_actions.addWidget(self.preview_clean_btn)
        c_actions.addWidget(self.play_btn)
        c_actions.addStretch()
        c_actions.addWidget(self.open_folder_btn)
        c_actions.addWidget(self.another_btn)

        c_outer.addLayout(c_top)
        c_outer.addLayout(c_actions)

        self.completed_card.setVisible(False)
        lay.addWidget(self.completed_card)
        lay.addStretch()
        scroll.setWidget(page)
        return scroll

    def _build_settings_page(self) -> QWidget:
        page = QWidget()
        page.setObjectName("ScrollPage")
        lay = QVBoxLayout(page)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(16)

        card = QFrame()
        card.setObjectName("Card")
        c_lay = QVBoxLayout(card)
        c_lay.setContentsMargins(24, 22, 24, 22)
        c_lay.setSpacing(16)

        self.sp_title = QLabel()
        self.sp_title.setStyleSheet("font-size: 16px; font-weight: 700;")
        self.sp_sub = QLabel()
        self.sp_sub.setObjectName("MutedText")
        c_lay.addWidget(self.sp_title)
        c_lay.addWidget(self.sp_sub)

        lang_row = QHBoxLayout()
        lang_txt = QVBoxLayout()
        self.sp_lang_title = QLabel()
        self.sp_lang_title.setObjectName("SettingTitle")
        self.sp_lang_desc = QLabel()
        self.sp_lang_desc.setObjectName("MutedText")
        lang_txt.addWidget(self.sp_lang_title)
        lang_txt.addWidget(self.sp_lang_desc)
        self.sp_lang_combo = QComboBox()
        self.sp_lang_combo.setMinimumWidth(180)
        self.sp_lang_combo.addItem("English", "en")
        self.sp_lang_combo.addItem("العربية", "ar")
        self.sp_lang_combo.currentIndexChanged.connect(self._on_settings_lang_changed)
        lang_row.addLayout(lang_txt, stretch=1)
        lang_row.addWidget(self.sp_lang_combo)
        c_lay.addLayout(lang_row)

        theme_row = QHBoxLayout()
        theme_txt = QVBoxLayout()
        self.sp_theme_title = QLabel()
        self.sp_theme_title.setObjectName("SettingTitle")
        self.sp_theme_desc = QLabel()
        self.sp_theme_desc.setObjectName("MutedText")
        theme_txt.addWidget(self.sp_theme_title)
        theme_txt.addWidget(self.sp_theme_desc)
        self.sp_theme_combo = QComboBox()
        self.sp_theme_combo.setMinimumWidth(180)
        self.sp_theme_combo.addItem("", "dark")
        self.sp_theme_combo.addItem("", "light")
        self.sp_theme_combo.currentIndexChanged.connect(self._on_settings_theme_changed)
        theme_row.addLayout(theme_txt, stretch=1)
        theme_row.addWidget(self.sp_theme_combo)
        c_lay.addLayout(theme_row)

        perf_row = QHBoxLayout()
        perf_txt = QVBoxLayout()
        self.sp_perf_title = QLabel()
        self.sp_perf_title.setObjectName("SettingTitle")
        self.sp_perf_desc = QLabel()
        self.sp_perf_desc.setObjectName("MutedText")
        perf_txt.addWidget(self.sp_perf_title)
        perf_txt.addWidget(self.sp_perf_desc)
        self.sp_perf_combo = QComboBox()
        self.sp_perf_combo.setMinimumWidth(180)
        self.sp_perf_combo.addItem("", "eco")
        self.sp_perf_combo.addItem("", "balanced")
        self.sp_perf_combo.addItem("", "performance")
        self.sp_perf_combo.setCurrentIndex(["eco", "balanced", "performance"].index(self.performance_mode))
        self.sp_perf_combo.currentIndexChanged.connect(self._on_perf_changed)
        perf_row.addLayout(perf_txt, stretch=1)
        perf_row.addWidget(self.sp_perf_combo)
        c_lay.addLayout(perf_row)

        threads_row = QHBoxLayout()
        threads_txt = QVBoxLayout()
        self.sp_threads_title = QLabel()
        self.sp_threads_title.setObjectName("SettingTitle")
        self.sp_threads_desc = QLabel()
        self.sp_threads_desc.setObjectName("MutedText")
        threads_txt.addWidget(self.sp_threads_title)
        threads_txt.addWidget(self.sp_threads_desc)
        self.sp_threads_combo = QComboBox()
        self.sp_threads_combo.setMinimumWidth(180)
        for val in (0, 1, 2, 4, 8):
            self.sp_threads_combo.addItem("" if val == 0 else str(val), val)
        idx = self.sp_threads_combo.findData(self.cpu_threads)
        self.sp_threads_combo.setCurrentIndex(idx if idx >= 0 else 0)
        self.sp_threads_combo.currentIndexChanged.connect(self._on_threads_changed)
        threads_row.addLayout(threads_txt, stretch=1)
        threads_row.addWidget(self.sp_threads_combo)
        c_lay.addLayout(threads_row)

        hpf_row = QHBoxLayout()
        hpf_txt = QVBoxLayout()
        self.sp_hpf_title = QLabel()
        self.sp_hpf_title.setObjectName("SettingTitle")
        self.sp_hpf_desc = QLabel()
        self.sp_hpf_desc.setObjectName("MutedText")
        hpf_txt.addWidget(self.sp_hpf_title)
        hpf_txt.addWidget(self.sp_hpf_desc)
        self.sp_hpf_combo = QComboBox()
        self.sp_hpf_combo.setMinimumWidth(180)
        for val in (0, 50, 70, 100):
            self.sp_hpf_combo.addItem("" if val == 0 else f"{val} Hz", val)
        hpf_idx = self.sp_hpf_combo.findData(self.highpass_hz)
        self.sp_hpf_combo.setCurrentIndex(hpf_idx if hpf_idx >= 0 else 2)
        self.sp_hpf_combo.currentIndexChanged.connect(self._on_hpf_changed)
        hpf_row.addLayout(hpf_txt, stretch=1)
        hpf_row.addWidget(self.sp_hpf_combo)
        c_lay.addLayout(hpf_row)

        logs_row = QHBoxLayout()
        logs_txt = QVBoxLayout()
        self.sp_logs_title = QLabel()
        self.sp_logs_title.setObjectName("SettingTitle")
        self.sp_logs_desc = QLabel()
        self.sp_logs_desc.setObjectName("MutedText")
        logs_txt.addWidget(self.sp_logs_title)
        logs_txt.addWidget(self.sp_logs_desc)
        self.sp_logs_btn = QPushButton()
        self.sp_logs_btn.setIcon(_icon("folder"))
        self.sp_logs_btn.setCursor(Qt.PointingHandCursor)
        self.sp_logs_btn.clicked.connect(lambda: _open_in_file_manager(Path.home() / ".sukoon"))
        logs_row.addLayout(logs_txt, stretch=1)
        logs_row.addWidget(self.sp_logs_btn)
        c_lay.addLayout(logs_row)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.sp_reset_btn = QPushButton()
        self.sp_reset_btn.setIcon(_icon("refresh"))
        self.sp_reset_btn.setCursor(Qt.PointingHandCursor)
        self.sp_reset_btn.clicked.connect(self._reset_defaults)
        btn_row.addWidget(self.sp_reset_btn)
        c_lay.addLayout(btn_row)

        lay.addWidget(card)
        lay.addStretch()
        return page

    def _build_about_page(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        page = QWidget()
        page.setObjectName("ScrollPage")
        lay = QVBoxLayout(page)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(16)

        # App Info Card (General + Technical)
        app_card = QFrame()
        app_card.setObjectName("Card")
        a_lay = QVBoxLayout(app_card)
        a_lay.setContentsMargins(24, 22, 24, 22)
        a_lay.setSpacing(12)

        self.ab_title = QLabel()
        self.ab_title.setStyleSheet("font-size: 18px; font-weight: 700;")

        self.ab_gen_title = QLabel()
        self.ab_gen_title.setStyleSheet("font-size: 14px; font-weight: 600; color: #55C4B0;")
        self.ab_desc = QLabel()
        self.ab_desc.setObjectName("MutedText")
        self.ab_desc.setWordWrap(True)
        self.ab_desc.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)

        a_lay.addWidget(self.ab_title)
        a_lay.addSpacing(2)
        a_lay.addWidget(self.ab_gen_title)
        a_lay.addWidget(self.ab_desc)

        update_row = QHBoxLayout()
        update_row.setSpacing(12)
        self.check_updates_btn = QPushButton()
        self.check_updates_btn.setCursor(Qt.PointingHandCursor)
        self.check_updates_btn.clicked.connect(lambda: self._start_update_check(manual=True))
        self.update_status_lbl = QLabel()
        self.update_status_lbl.setObjectName("MutedText")
        self.update_status_lbl.setWordWrap(True)
        update_row.addWidget(self.check_updates_btn)
        update_row.addWidget(self.update_status_lbl, stretch=1)
        a_lay.addSpacing(4)
        a_lay.addLayout(update_row)

        # Developer Card (Avatar + Software Engineer + Bio + Social Icon Buttons)
        dev_card = QFrame()
        dev_card.setObjectName("Card")
        d_lay = QHBoxLayout(dev_card)
        d_lay.setContentsMargins(24, 20, 24, 20)
        d_lay.setSpacing(18)

        avatar_lbl = QLabel()
        avatar_path = _assets_dir() / "avatar.png"
        if avatar_path.is_file():
            avatar_lbl.setPixmap(rounded_pixmap(str(avatar_path), 76))
        avatar_lbl.setFixedSize(76, 76)

        dev_info = QVBoxLayout()
        dev_info.setSpacing(4)
        self.ab_dev_name_lbl = QLabel()
        self.ab_dev_name_lbl.setStyleSheet("font-size: 16px; font-weight: 700;")
        self.ab_dev_role_lbl = QLabel()
        self.ab_dev_role_lbl.setStyleSheet("font-size: 12px; font-weight: 600; color: #55C4B0;")
        self.ab_dev_bio_lbl = QLabel()
        self.ab_dev_bio_lbl.setObjectName("MutedText")
        self.ab_dev_bio_lbl.setWordWrap(True)
        self.ab_dev_bio_lbl.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)

        social_row = QHBoxLayout()
        social_row.setSpacing(8)
        self.social_btns: list[tuple[QPushButton, str]] = []
        for icon_name, label_key, url in SOCIAL_LINKS:
            btn = QPushButton()
            btn.setIcon(_icon(icon_name))
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _=False, u=url: QDesktopServices.openUrl(QUrl(u)))
            social_row.addWidget(btn)
            self.social_btns.append((btn, label_key))
        social_row.addStretch()

        dev_info.addWidget(self.ab_dev_name_lbl)
        dev_info.addWidget(self.ab_dev_role_lbl)
        dev_info.addWidget(self.ab_dev_bio_lbl)
        dev_info.addSpacing(6)
        dev_info.addLayout(social_row)

        d_lay.addWidget(avatar_lbl, alignment=Qt.AlignTop)
        d_lay.addLayout(dev_info, stretch=1)

        lay.addWidget(app_card)
        lay.addWidget(dev_card)
        lay.addStretch()
        scroll.setWidget(page)
        return scroll

    def _switch_page(self, index: int) -> None:
        self.pages.setCurrentIndex(index)
        self.nav_home.setActive(index == 0)
        self.nav_settings.setActive(index == 1)
        self.nav_about.setActive(index == 2)

    def _check_env(self) -> None:
        problems = check_environment()
        if problems:
            QMessageBox.warning(self, tr(self.lang, "env_error_title"), "\n".join(problems))

    def _start_update_check(self, manual: bool = True) -> None:
        if self._update_worker and self._update_worker.isRunning():
            return
        if manual:
            self.check_updates_btn.setEnabled(False)
            self.check_updates_btn.setText(tr(self.lang, "checking_updates"))
            self._update_status_key = ""
            self.update_status_lbl.setText("")
        self._update_worker = UpdateCheckWorker(manual=manual)
        self._update_worker.result_ready.connect(self._on_update_checked)
        self._update_worker.start()

    def _on_update_checked(self, result: UpdateResult, manual: bool) -> None:
        self.check_updates_btn.setEnabled(True)
        self.check_updates_btn.setText(tr(self.lang, "check_updates"))
        if result.status == "update_available":
            self._update_status_key = ""
            self.update_status_lbl.setText("")
            box = QMessageBox(self)
            box.setIcon(QMessageBox.Information)
            box.setWindowTitle(tr(self.lang, "update_available_title"))
            box.setText(
                tr(
                    self.lang,
                    "update_available_msg",
                    ver=result.latest_version,
                    cur=APP_VERSION,
                )
            )
            dl_btn = box.addButton(tr(self.lang, "update_download_btn"), QMessageBox.AcceptRole)
            box.addButton(tr(self.lang, "update_later_btn"), QMessageBox.RejectRole)
            box.exec()
            if box.clickedButton() == dl_btn:
                QDesktopServices.openUrl(QUrl(result.release_url))
        elif manual:
            self._update_status_key = (
                "update_latest_msg" if result.status == "up_to_date" else "update_error_msg"
            )
            self.update_status_lbl.setText(
                tr(self.lang, self._update_status_key, cur=APP_VERSION)
            )

    def _toggle_theme(self) -> None:
        self.theme = "light" if self.theme == "dark" else "dark"
        self._settings.setValue("theme", self.theme)
        self._apply_theme()

    def _on_settings_theme_changed(self, idx: int) -> None:
        new_theme = self.sp_theme_combo.itemData(idx)
        if new_theme and new_theme != self.theme:
            self.theme = new_theme
            self._settings.setValue("theme", self.theme)
            self._apply_theme()

    def _apply_theme(self) -> None:
        app = QApplication.instance()
        if app is not None:
            _apply_palette(app, self.theme)
            app.setStyleSheet(build_stylesheet(self.theme))

        c = PALETTES[self.theme]
        self.theme_btn.setIcon(_icon("sun" if self.theme == "dark" else "moon"))
        self.theme_btn.setToolTip(
            tr(self.lang, "theme_tooltip_light" if self.theme == "dark" else "theme_tooltip_dark")
        )
        self.ab_gen_title.setStyleSheet(f"font-size: 14px; font-weight: 600; color: {c['accent']};")
        self.ab_dev_role_lbl.setStyleSheet(f"font-size: 12px; font-weight: 600; color: {c['accent']};")

        self.sup_slider.setTheme(self.theme)
        self.ring.setTheme(self.theme)
        self.proc_wave.setTheme(self.theme)
        self.drop_card.wave.setTheme(self.theme)
        self.nav_home.setTheme(self.theme)
        self.nav_settings.setTheme(self.theme)
        self.nav_about.setTheme(self.theme)

        self.sp_theme_combo.blockSignals(True)
        self.sp_theme_combo.setCurrentIndex(1 if self.theme == "light" else 0)
        self.sp_theme_combo.blockSignals(False)
        self._update_suppression_feedback(self.sup_slider.value())

    def _toggle_language(self) -> None:
        self.lang = "ar" if self.lang == "en" else "en"
        self._settings.setValue("lang", self.lang)
        self._apply_language()

    def _on_settings_lang_changed(self, idx: int) -> None:
        new_lang = self.sp_lang_combo.itemData(idx)
        if new_lang and new_lang != self.lang:
            self.lang = new_lang
            self._settings.setValue("lang", self.lang)
            self._apply_language()

    def _apply_language(self) -> None:
        direction = Qt.RightToLeft if self.lang == "ar" else Qt.LeftToRight
        QApplication.instance().setLayoutDirection(direction)
        self.setLayoutDirection(direction)

        self.setWindowTitle(tr(self.lang, "app_name"))
        self.title_lbl.setText(tr(self.lang, "app_name"))
        self.subtitle_lbl.setText(tr(self.lang, "app_subtitle"))
        self.nav_home.setLabel(tr(self.lang, "nav_home"))
        self.nav_settings.setLabel(tr(self.lang, "nav_settings"))
        self.nav_about.setLabel(tr(self.lang, "nav_about"))
        self.lang_btn.setText(tr(self.lang, "lang_button"))
        self.lang_btn.setToolTip(tr(self.lang, "lang_tooltip"))

        self.drop_card.title_lbl.setText(tr(self.lang, "drop_title"))
        self.drop_card.sub_lbl.setText(tr(self.lang, "drop_sub"))
        self.drop_card.formats_lbl.setText(tr(self.lang, "drop_formats"))
        self.drop_card.browse_btn.setText(tr(self.lang, "browse_files"))
        self.drop_card.add_more_btn.setText(tr(self.lang, "add_more"))
        self.drop_card.clear_btn.setText(tr(self.lang, "clear_queue"))
        self.drop_card.start_btn.setText(tr(self.lang, "start_processing"))

        self.settings_card_title.setText(tr(self.lang, "settings_title"))
        self.sup_lbl.setText(tr(self.lang, "suppression_label"))
        for _val, (btn, key) in self.preset_btns.items():
            btn.setText(tr(self.lang, key))
        self._update_suppression_feedback(self.sup_slider.value())

        self.out_title.setText(tr(self.lang, "output_folder"))
        self.out_desc.setText(tr(self.lang, "output_folder_desc"))
        self._update_output_edit()

        self.cancel_btn.setText(tr(self.lang, "cancel"))
        self.preview_orig_btn.setText(tr(self.lang, "preview_original"))
        self.preview_clean_btn.setText(tr(self.lang, "preview_cleaned"))
        self.open_folder_btn.setText(tr(self.lang, "open_folder"))
        self.another_btn.setText(tr(self.lang, "process_another"))
        self._update_preview_buttons()
        self._update_play_button()

        self.sp_title.setText(tr(self.lang, "settings_page_title"))
        self.sp_sub.setText(tr(self.lang, "settings_page_sub"))
        self.sp_lang_title.setText(tr(self.lang, "default_lang"))
        self.sp_lang_desc.setText(tr(self.lang, "default_lang_desc"))
        self.sp_lang_combo.blockSignals(True)
        self.sp_lang_combo.setCurrentIndex(1 if self.lang == "ar" else 0)
        self.sp_lang_combo.blockSignals(False)
        self.sp_theme_title.setText(tr(self.lang, "theme_setting"))
        self.sp_theme_desc.setText(tr(self.lang, "theme_setting_desc"))
        self.sp_theme_combo.setItemText(0, tr(self.lang, "theme_dark"))
        self.sp_theme_combo.setItemText(1, tr(self.lang, "theme_light"))
        self.sp_perf_title.setText(tr(self.lang, "perf_setting"))
        self.sp_perf_desc.setText(tr(self.lang, "perf_setting_desc"))
        self.sp_perf_combo.setItemText(0, tr(self.lang, "perf_eco"))
        self.sp_perf_combo.setItemText(1, tr(self.lang, "perf_balanced"))
        self.sp_perf_combo.setItemText(2, tr(self.lang, "perf_performance"))
        self.sp_threads_title.setText(tr(self.lang, "threads_setting"))
        self.sp_threads_desc.setText(tr(self.lang, "threads_setting_desc"))
        self.sp_threads_combo.setItemText(0, tr(self.lang, "threads_auto"))
        self.sp_hpf_title.setText(tr(self.lang, "hpf_setting"))
        self.sp_hpf_desc.setText(tr(self.lang, "hpf_setting_desc"))
        self.sp_hpf_combo.setItemText(0, tr(self.lang, "hpf_off"))
        self.theme_btn.setToolTip(
            tr(self.lang, "theme_tooltip_light" if self.theme == "dark" else "theme_tooltip_dark")
        )
        self.sp_logs_title.setText(tr(self.lang, "logs_title"))
        self.sp_logs_desc.setText(tr(self.lang, "logs_desc"))
        self.sp_logs_btn.setText(tr(self.lang, "open_logs"))
        self.sp_reset_btn.setText(tr(self.lang, "reset_defaults"))

        self.ab_title.setText(tr(self.lang, "about_title"))
        self.ab_gen_title.setText(tr(self.lang, "about_general_title"))
        self.ab_desc.setText(tr(self.lang, "about_desc"))
        self.ab_dev_name_lbl.setText(tr(self.lang, "about_dev_name"))
        self.ab_dev_role_lbl.setText(tr(self.lang, "about_dev_role"))
        self.ab_dev_bio_lbl.setText(tr(self.lang, "about_dev_bio"))
        for btn, label_key in self.social_btns:
            btn.setText(tr(self.lang, label_key))

        is_checking = bool(self._update_worker and self._update_worker.isRunning())
        self.check_updates_btn.setText(
            tr(self.lang, "checking_updates" if is_checking else "check_updates")
        )
        if self._update_status_key:
            self.update_status_lbl.setText(
                tr(self.lang, self._update_status_key, cur=APP_VERSION)
            )

        self.sidebar_ver_lbl.setText(f"v{APP_VERSION}")

        self._refresh_state()

    def _on_suppression_changed(self, val: int) -> None:
        self._settings.setValue("suppression", val)
        self._update_suppression_feedback(val)

    def _update_suppression_feedback(self, val: int) -> None:
        self.sup_val_lbl.setText(tr(self.lang, "suppression_value", val=val))
        c = PALETTES[self.theme]
        for p_val, (btn, _key) in self.preset_btns.items():
            btn.setProperty("active", val == p_val)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        if val > 50:
            self.sup_val_lbl.setStyleSheet("font-weight: 700; color: #E05252;")
            self.sup_hint_lbl.setStyleSheet("font-size: 13px; color: #E05252;")
            self.sup_hint_lbl.setText(tr(self.lang, "suppression_warn"))
        else:
            self.sup_val_lbl.setStyleSheet(f"font-weight: 700; color: {c['accent']};")
            self.sup_hint_lbl.setStyleSheet(f"font-size: 13px; color: {c['muted']};")
            self.sup_hint_lbl.setText(tr(self.lang, "suppression_safe"))

    def _update_output_edit(self) -> None:
        if self.output_dir is None:
            self.out_path_edit.setText(tr(self.lang, "output_same"))
        else:
            self.out_path_edit.setText(str(self.output_dir))
        self.out_path_edit.setCursorPosition(0)

    def _choose_output_dir(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, tr(self.lang, "output_folder"))
        if folder:
            self.output_dir = Path(folder)
            self._settings.setValue("output_dir", str(self.output_dir))
            self._update_output_edit()

    def _on_perf_changed(self, idx: int) -> None:
        mode = self.sp_perf_combo.itemData(idx)
        if mode:
            self.performance_mode = mode
            self._settings.setValue("performance_mode", mode)

    def _on_threads_changed(self, idx: int) -> None:
        val = self.sp_threads_combo.itemData(idx)
        if val is not None:
            self.cpu_threads = int(val)
            self._settings.setValue("cpu_threads", self.cpu_threads)

    def _on_hpf_changed(self, idx: int) -> None:
        val = self.sp_hpf_combo.itemData(idx)
        if val is not None:
            self.highpass_hz = int(val)
            self._settings.setValue("highpass_hz", self.highpass_hz)

    def _reset_defaults(self) -> None:
        self.sup_slider.setValue(20)
        self.output_dir = None
        self.performance_mode = "balanced"
        self.cpu_threads = 0
        self.highpass_hz = 70
        self.sp_perf_combo.setCurrentIndex(1)
        self.sp_threads_combo.setCurrentIndex(0)
        self.sp_hpf_combo.setCurrentIndex(2)
        self._settings.remove("output_dir")
        self._settings.setValue("performance_mode", "balanced")
        self._settings.setValue("cpu_threads", 0)
        self._settings.setValue("highpass_hz", 70)
        self._update_output_edit()

    def _browse_files(self) -> None:
        exts = " ".join(f"*{e}" for e in (*AUDIO_EXTS, *VIDEO_EXTS))
        files, _ = QFileDialog.getOpenFileNames(
            self,
            tr(self.lang, "browse_files"),
            "",
            f"Media Files ({exts});;All Files (*)",
        )
        if files:
            self._add_files(files)

    def _add_files(self, paths: list[str]) -> None:
        self._stop_playback()
        self.queue.add_paths(paths)
        self.completed_card.setVisible(False)
        self._refresh_state()

    def _remove_item(self, item_id: int) -> None:
        if self.queue.remove(item_id):
            self._refresh_state()

    def _move_item_up(self, item_id: int) -> None:
        if self.queue.move_up(item_id):
            self._refresh_state()

    def _move_item_down(self, item_id: int) -> None:
        if self.queue.move_down(item_id):
            self._refresh_state()

    def _open_item_folder(self, item: QueueItem) -> None:
        if item.output and item.output.exists():
            _open_in_file_manager(item.output)

    def _clear_files(self) -> None:
        self._stop_playback()
        self.queue.clear()
        self.completed_card.setVisible(False)
        self.ring.setValue(0)
        self.progress_bar.setValue(0)
        self._refresh_state()

    def _is_running(self) -> bool:
        return self.worker is not None and self.worker.isRunning()

    def _refresh_state(self) -> None:
        running = self._is_running()
        has_todo = any(i.status is not FileStatus.DONE for i in self.queue.items)

        self.drop_card.sync_queue(self.queue.items, self.lang)
        self.drop_card.start_btn.setEnabled(has_todo and not running)
        self.drop_card.add_more_btn.setEnabled(not running)
        self.drop_card.clear_btn.setEnabled(bool(self.queue.items) and not running)
        self.sup_slider.setEnabled(not running)
        for btn, _key in self.preset_btns.values():
            btn.setEnabled(not running)
        self.out_browse_btn.setEnabled(not running)
        self.cancel_btn.setEnabled(running)
        self.proc_wave.setActive(running)

        if not running and not self.completed_card.isVisible():
            self.proc_title_lbl.setText(tr(self.lang, "status_idle_title"))
            self.proc_sub_lbl.setText(tr(self.lang, "status_idle_sub"))

    def _start_processing(self) -> None:
        todo = self.queue.reset_for_new_batch()
        if not todo:
            return
        self._stop_playback()
        self.completed_card.setVisible(False)
        self._last_source = None
        self._last_output = None
        self._preview_mode = "cleaned"
        self._total_in_batch = len(todo)
        self._current_index = 0
        self.ring.setValue(0)
        self.progress_bar.setValue(0)

        self.worker = BatchWorker(
            todo,
            self.sup_slider.value(),
            self.output_dir,
            performance_mode=self.performance_mode,
            cpu_threads=self.cpu_threads,
            highpass_hz=self.highpass_hz,
        )
        self.worker.item_started.connect(self._on_item_started)
        self.worker.item_stage.connect(self._on_item_stage)
        self.worker.item_progress.connect(self._on_item_progress)
        self.worker.item_finished.connect(self._on_item_finished)
        self.worker.item_failed.connect(self._on_item_failed)
        self.worker.item_cancelled.connect(self._on_item_cancelled)
        self.worker.batch_finished.connect(self._on_batch_finished)
        self.worker.start()
        self._refresh_state()

    def _cancel_processing(self) -> None:
        if self._is_running():
            assert self.worker is not None
            self.worker.request_cancel()
            self.cancel_btn.setEnabled(False)
            self.proc_sub_lbl.setText(tr(self.lang, "cancelling"))

    def _on_item_started(self, item_id: int) -> None:
        self._current_index += 1
        for item in self.queue.items:
            if item.id == item_id:
                item.status = FileStatus.PROCESSING
                item.message = ""
                break
        self.drop_card.refresh_row(item_id, self.lang)
        self.proc_title_lbl.setText(tr(self.lang, "status_processing_title"))
        if self._total_in_batch > 1:
            self.proc_sub_lbl.setText(
                tr(self.lang, "status_batch", current=self._current_index, total=self._total_in_batch)
            )
        else:
            self.proc_sub_lbl.setText(tr(self.lang, "status_processing_sub"))

    def _on_item_stage(self, item_id: int, stage: Stage) -> None:
        stage_text = tr(self.lang, f"stage_{stage.name}")
        for item in self.queue.items:
            if item.id == item_id:
                item.message = stage_text
                break
        self.drop_card.refresh_row(item_id, self.lang)
        self.proc_title_lbl.setText(stage_text)
        base = (self._current_index - 1) / max(1, self._total_in_batch)
        pct = int((base + stage.fraction / max(1, self._total_in_batch)) * 100)
        self.ring.setValue(pct)
        self.progress_bar.setValue(pct)

    def _on_item_progress(self, _item_id: int, frac: float) -> None:
        base = (self._current_index - 1) / max(1, self._total_in_batch)
        stage_span = 0.30 + 0.50 * max(0.0, min(1.0, frac))
        pct = int((base + stage_span / max(1, self._total_in_batch)) * 100)
        self.ring.setValue(pct)
        self.progress_bar.setValue(pct)

    def _on_item_finished(self, item_id: int, out_path: str) -> None:
        path = Path(out_path)
        self._last_output = path
        for item in self.queue.items:
            if item.id == item_id:
                item.status = FileStatus.DONE
                item.output = path
                item.message = path.name
                self._last_source = item.path
                break
        self.drop_card.refresh_row(item_id, self.lang)

    def _on_item_failed(self, item_id: int, error: str) -> None:
        for item in self.queue.items:
            if item.id == item_id:
                item.status = FileStatus.FAILED
                item.message = error
                break
        self.drop_card.refresh_row(item_id, self.lang)

    def _on_item_cancelled(self, item_id: int) -> None:
        for item in self.queue.items:
            if item.id == item_id:
                item.status = FileStatus.QUEUED
                item.message = ""
                break
        self.drop_card.refresh_row(item_id, self.lang)

    def _on_batch_finished(self, done: int, failed: int, cancelled: bool) -> None:
        self.worker = None
        if cancelled:
            self.ring.setValue(0)
            self.progress_bar.setValue(0)
            self.proc_title_lbl.setText(tr(self.lang, "status_cancelled"))
            self.proc_sub_lbl.setText(tr(self.lang, "status_idle_sub"))
            self._refresh_state()
            return

        if done > 0:
            self.ring.setValue(100)
            self.progress_bar.setValue(100)

        if done > 0 and self._last_output is not None:
            self.done_title_lbl.setText(tr(self.lang, "completed_title"))
            if done + failed > 1:
                self.done_sub_lbl.setText(tr(self.lang, "completed_batch_sub", done=done, failed=failed))
            else:
                self.done_sub_lbl.setText(tr(self.lang, "completed_sub"))

            self.done_file_lbl.setText(self._last_output.name)
            size_txt = _format_size(self._last_output.stat().st_size) if self._last_output.is_file() else ""
            dur_txt = _format_duration(self._last_output)
            self.done_meta_lbl.setText(f"{size_txt}  ·  {dur_txt}" if dur_txt else size_txt)
            self._compute_matched_volumes()
            self._preview_mode = "cleaned"
            self._update_preview_buttons()
            self.completed_card.setVisible(True)
            self.proc_title_lbl.setText(tr(self.lang, "completed_title"))
            self.proc_sub_lbl.setText(tr(self.lang, "completed_sub"))
        elif failed > 0:
            first_err = next((i.message for i in self.queue.items if i.status is FileStatus.FAILED), "")
            self.proc_title_lbl.setText(tr(self.lang, "failed_title"))
            self.proc_sub_lbl.setText(first_err)

        self._refresh_state()

    def _compute_matched_volumes(self) -> None:
        self._preview_volumes = {"original": 0.9, "cleaned": 0.9}
        if not self._last_source or not self._last_output:
            return
        try:
            orig, _ = sf.read(str(self._last_source), dtype="float32")
            cln, _ = sf.read(str(self._last_output), dtype="float32")
            rms_o = float(np.sqrt(np.mean(orig ** 2))) + 1e-8
            rms_c = float(np.sqrt(np.mean(cln ** 2))) + 1e-8
            if rms_o > rms_c:
                self._preview_volumes["original"] = max(0.25, min(0.9, 0.9 * (rms_c / rms_o)))
            elif rms_c > rms_o:
                self._preview_volumes["cleaned"] = max(0.25, min(0.9, 0.9 * (rms_o / rms_c)))
        except Exception:
            pass

    def _update_preview_buttons(self) -> None:
        has_orig = self._last_source is not None and self._last_source.is_file()
        self.preview_orig_btn.setEnabled(has_orig)
        for mode, btn in (("original", self.preview_orig_btn), ("cleaned", self.preview_clean_btn)):
            btn.setProperty("active", self._preview_mode == mode)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _set_preview_mode(self, mode: str) -> None:
        if mode == self._preview_mode:
            return
        self._preview_mode = mode
        self._update_preview_buttons()
        if self._player.playbackState() == QMediaPlayer.PlayingState:
            pos = self._player.position()
            target = self._last_source if mode == "original" else self._last_output
            if target and target.is_file():
                self._play_file(target, self._preview_volumes.get(mode, 0.9), seek_ms=pos)

    def _on_media_status(self, status: QMediaPlayer.MediaStatus) -> None:
        if status == QMediaPlayer.LoadedMedia and self._pending_seek_ms is not None:
            pos = self._pending_seek_ms
            self._pending_seek_ms = None
            if pos > 0:
                self._player.setPosition(pos)

    def _on_player_error(self, _error, message: str) -> None:
        target = self._last_source if self._preview_mode == "original" else self._last_output
        if message:
            self.proc_sub_lbl.setText(message)
        if target and target.is_file():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(target)))

    def _play_file(self, target: Path, volume: float, seek_ms: int | None = None) -> None:
        self._audio_out.setDevice(QMediaDevices.defaultAudioOutput())
        self._player.stop()
        self._pending_seek_ms = seek_ms
        self._player.setSource(QUrl.fromLocalFile(str(target)))
        self._audio_out.setVolume(volume)
        self._player.play()

    def _update_play_button(self) -> None:
        playing = self._player.playbackState() == QMediaPlayer.PlayingState
        self.play_btn.setIcon(_icon("stop" if playing else "play"))
        self.play_btn.setText(tr(self.lang, "stop" if playing else "play"))

    def _on_playback_state(self, _state) -> None:
        self._update_play_button()

    def _toggle_play(self) -> None:
        if self._player.playbackState() == QMediaPlayer.PlayingState:
            self._player.stop()
            return
        target = self._last_source if self._preview_mode == "original" else self._last_output
        if target and target.is_file():
            self._play_file(target, self._preview_volumes.get(self._preview_mode, 0.9))

    def _stop_playback(self) -> None:
        if self._player.playbackState() != QMediaPlayer.StoppedState:
            self._player.stop()

    def _open_completed_folder(self) -> None:
        if self._last_output and self._last_output.exists():
            _open_in_file_manager(self._last_output)

    def _reset_for_another(self) -> None:
        self._clear_files()


def _apply_palette(app: QApplication, theme: str = "dark") -> None:
    c = PALETTES.get(theme, PALETTES["dark"])
    pal = QPalette()
    pal.setColor(QPalette.Window, QColor(c["bg"]))
    pal.setColor(QPalette.WindowText, QColor(c["text"]))
    pal.setColor(QPalette.Base, QColor(c["chip"]))
    pal.setColor(QPalette.AlternateBase, QColor(c["card"]))
    pal.setColor(QPalette.Text, QColor(c["text"]))
    pal.setColor(QPalette.Button, QColor(c["btn_bg"]))
    pal.setColor(QPalette.ButtonText, QColor(c["text"]))
    pal.setColor(QPalette.Highlight, QColor(c["accent"]))
    pal.setColor(QPalette.HighlightedText, QColor(c["accent_text"]))
    app.setPalette(pal)


def main() -> None:
    setup_logging()
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    _apply_palette(app, "dark")
    app.setApplicationName("Sukoon")
    app.setStyleSheet(STYLESHEET)

    win = SukoonWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

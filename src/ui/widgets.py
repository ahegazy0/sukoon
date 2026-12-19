from __future__ import annotations

import math
from PySide6.QtCore import QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import (
    QColor,
    QFont,
    QIcon,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PySide6.QtWidgets import (
    QAbstractButton,
    QToolButton,
    QWidget,
)


def rounded_pixmap(path: str, size: int) -> QPixmap:
    src = QPixmap(path)
    if src.isNull():
        return QPixmap()
    scaled = src.scaled(size, size, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
    out = QPixmap(size, size)
    out.fill(Qt.transparent)
    p = QPainter(out)
    p.setRenderHint(QPainter.Antialiasing)
    clip = QPainterPath()
    clip.addEllipse(0, 0, size, size)
    p.setClipPath(clip)
    x = (size - scaled.width()) // 2
    y = (size - scaled.height()) // 2
    p.drawPixmap(x, y, scaled)
    p.end()
    return out


class AttenuationSlider(QWidget):
    """0-100 dB slider with 0/20/50/100 markers and safe-to-red zone feedback."""

    valueChanged = Signal(int)

    def __init__(self, initial: int = 20, parent=None) -> None:
        super().__init__(parent)
        self._value = max(0, min(100, initial))
        self._dragging = False
        self._theme = "dark"
        self.setFixedHeight(44)
        self.setCursor(Qt.PointingHandCursor)

    def setTheme(self, theme: str) -> None:
        self._theme = theme
        self.update()

    def value(self) -> int:
        return self._value

    def setValue(self, val: int) -> None:
        val = max(0, min(100, int(val)))
        if val != self._value:
            self._value = val
            self.update()
            self.valueChanged.emit(val)

    def _x_to_val(self, x: float) -> int:
        pad = 10.0
        span = max(1.0, self.width() - 2 * pad)
        ratio = max(0.0, min(1.0, (x - pad) / span))
        if self.layoutDirection() == Qt.RightToLeft:
            ratio = 1.0 - ratio
        return round(ratio * 100)

    def _val_to_x(self, val: int) -> float:
        pad = 10.0
        span = max(1.0, self.width() - 2 * pad)
        ratio = val / 100.0
        if self.layoutDirection() == Qt.RightToLeft:
            ratio = 1.0 - ratio
        return pad + ratio * span

    def mousePressEvent(self, event) -> None:
        if not self.isEnabled():
            return
        if event.button() == Qt.LeftButton:
            self._dragging = True
            self.setValue(self._x_to_val(event.position().x()))

    def mouseMoveEvent(self, event) -> None:
        if self._dragging and self.isEnabled():
            self.setValue(self._x_to_val(event.position().x()))

    def mouseReleaseEvent(self, event) -> None:
        self._dragging = False

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        pad = 10.0
        track_y = 11.0
        track_h = 6.0
        track_w = max(1.0, self.width() - 2 * pad)
        is_rtl = self.layoutDirection() == Qt.RightToLeft

        is_light = self._theme == "light"
        track_col = QColor("#D8DCE2") if is_light else QColor("#30343A")
        accent_col = QColor("#2A9D8F") if is_light else QColor("#55C4B0")
        muted_col = QColor("#5F6672") if is_light else QColor("#92989F")
        tick_col = QColor("#B0B6C0") if is_light else QColor("#4A505A")
        knob_col = QColor("#FFFFFF") if is_light else QColor("#F1F2F3")

        # Base track
        p.setPen(Qt.NoPen)
        p.setBrush(track_col)
        p.drawRoundedRect(QRectF(pad, track_y, track_w, track_h), 3, 3)

        # Active fill (0..50 teal, >50 transitions toward muted red)
        handle_x = self._val_to_x(self._value)
        if self._value > 0:
            grad = QLinearGradient(
                pad + track_w if is_rtl else pad,
                0,
                pad if is_rtl else pad + track_w,
                0,
            )
            grad.setColorAt(0.0, accent_col)
            grad.setColorAt(0.50, accent_col)
            grad.setColorAt(0.75, QColor("#D9825B"))
            grad.setColorAt(1.0, QColor("#E05252"))
            p.setBrush(grad)
            if is_rtl:
                p.drawRoundedRect(QRectF(handle_x, track_y, (pad + track_w) - handle_x, track_h), 3, 3)
            else:
                p.drawRoundedRect(QRectF(pad, track_y, handle_x - pad, track_h), 3, 3)

        # Tick marks and labels for 0, 20, 50, 100
        font = QFont(self.font())
        font.setPointSize(8)
        p.setFont(font)

        for tick in (0, 20, 50, 100):
            tx = self._val_to_x(tick)
            p.setPen(QPen(accent_col if tick == 20 else tick_col, 1.2))
            p.drawLine(int(tx), int(track_y + track_h + 2), int(tx), int(track_y + track_h + 6))

            label_color = accent_col if tick == 20 else (QColor("#E05252") if tick == 100 else muted_col)
            p.setPen(label_color)
            lbl_rect = QRectF(tx - 14, track_y + track_h + 7, 28, 14)
            p.drawText(lbl_rect, Qt.AlignCenter, str(tick))

        # Handle
        border_color = QColor("#E05252") if self._value > 50 else accent_col
        if not self.isEnabled():
            border_color.setAlpha(120)
        p.setPen(QPen(border_color, 2.2))
        p.setBrush(knob_col)
        p.drawEllipse(QRectF(handle_x - 8, track_y + track_h / 2 - 8, 16, 16))


class ToggleSwitch(QAbstractButton):
    def __init__(self, checked: bool = True, parent=None) -> None:
        super().__init__(parent)
        self.setCheckable(True)
        self.setChecked(checked)
        self.setFixedSize(44, 24)
        self.setCursor(Qt.PointingHandCursor)

    def sizeHint(self) -> QSize:
        return QSize(44, 24)

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        track_color = QColor("#55C4B0") if self.isChecked() else QColor("#30343A")
        if not self.isEnabled():
            track_color.setAlpha(110)

        p.setPen(Qt.NoPen)
        p.setBrush(track_color)
        p.drawRoundedRect(0, 0, self.width(), self.height(), 12, 12)

        knob_d = 18
        margin = 3
        is_rtl = self.layoutDirection() == Qt.RightToLeft
        on_right = self.isChecked() != is_rtl
        knob_x = self.width() - knob_d - margin if on_right else margin

        p.setBrush(QColor("#F1F2F3"))
        p.drawEllipse(knob_x, margin, knob_d, knob_d)


class CircularProgress(QWidget):
    """Lightweight circular progress ring painted with QPainter."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._value = 0
        self._theme = "dark"
        self.setFixedSize(112, 112)

    def setTheme(self, theme: str) -> None:
        self._theme = theme
        self.update()

    def setValue(self, value: int) -> None:
        self._value = max(0, min(100, int(value)))
        self.update()

    def value(self) -> int:
        return self._value

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        rect = QRectF(8, 8, self.width() - 16, self.height() - 16)

        is_light = self._theme == "light"
        track_pen = QPen(QColor("#D8DCE2") if is_light else QColor("#30343A"), 7, Qt.SolidLine, Qt.RoundCap)
        p.setPen(track_pen)
        p.drawArc(rect, 0, 360 * 16)

        if self._value > 0:
            arc_pen = QPen(QColor("#2A9D8F") if is_light else QColor("#55C4B0"), 7, Qt.SolidLine, Qt.RoundCap)
            p.setPen(arc_pen)
            span = -int(self._value / 100.0 * 360 * 16)
            p.drawArc(rect, 90 * 16, span)

        font = QFont(self.font())
        font.setPointSize(18)
        font.setBold(True)
        p.setFont(font)
        p.setPen(QColor("#181B20") if is_light else QColor("#F1F2F3"))
        p.drawText(self.rect(), Qt.AlignCenter, f"{self._value}%")


class WaveformWidget(QWidget):
    """Minimal vertical-bar audio waveform visualization."""

    _BASE_BARS = [
        0.18, 0.30, 0.52, 0.36, 0.78, 0.92, 0.62, 0.44, 0.85, 0.68,
        0.38, 0.54, 0.95, 0.74, 0.46, 0.60, 0.88, 0.50, 0.34, 0.72,
        0.84, 0.48, 0.30, 0.66, 0.90, 0.56, 0.40, 0.74, 0.42, 0.24,
    ]

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._phase = 0.0
        self._active = False
        self._theme = "dark"
        self.setMinimumHeight(42)

        self._timer = QTimer(self)
        self._timer.setInterval(70)
        self._timer.timeout.connect(self._tick)

    def setTheme(self, theme: str) -> None:
        self._theme = theme
        self.update()

    def setActive(self, active: bool) -> None:
        self._active = active
        if active:
            self._timer.start()
        else:
            self._timer.stop()
            self._phase = 0.0
        self.update()

    def _tick(self) -> None:
        self._phase += 0.35
        self.update()

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()
        n = len(self._BASE_BARS)
        step = w / max(1, n)
        bar_w = max(2.5, min(4.0, step * 0.48))
        mid_y = h / 2.0

        p.setPen(Qt.NoPen)
        for i, amp in enumerate(self._BASE_BARS):
            if self._active:
                mod = 0.55 + 0.45 * math.sin(self._phase + i * 0.45)
                val = max(0.14, min(1.0, amp * mod))
                alpha = int(130 + 125 * val)
            else:
                val = amp * 0.75
                edge_fade = 1.0 - abs((i - (n - 1) / 2.0) / (n / 2.0)) * 0.55
                alpha = int(95 + 110 * edge_fade)

            bar_h = max(4.0, val * (h - 6))
            x = i * step + (step - bar_w) / 2.0
            y = mid_y - bar_h / 2.0

            color = QColor("#2A9D8F") if self._theme == "light" else QColor("#55C4B0")
            color.setAlpha(alpha)
            p.setBrush(color)
            p.drawRoundedRect(QRectF(x, y, bar_w, bar_h), bar_w / 2.0, bar_w / 2.0)


class SidebarButton(QToolButton):
    def __init__(self, icon: QIcon, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("NavBtn")
        self.setCursor(Qt.PointingHandCursor)
        self.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        self.setIcon(icon)
        self.setIconSize(QSize(22, 22))
        self.setFixedSize(104, 80)
        self._theme = "dark"
        self._active = False

    def setLabel(self, text: str) -> None:
        self.setText(text)

    def setTheme(self, theme: str) -> None:
        self._theme = theme
        self.setActive(self._active)

    def setActive(self, active: bool) -> None:
        self._active = active
        self.setProperty("active", active)
        self.style().unpolish(self)
        self.style().polish(self)

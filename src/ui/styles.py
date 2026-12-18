from __future__ import annotations

PALETTES: dict[str, dict[str, str]] = {
    "dark": {
        "bg": "#111214",
        "sidebar": "#191B1E",
        "card": "#202327",
        "chip": "#191B1E",
        "border": "#30343A",
        "divider": "#24272C",
        "text": "#F1F2F3",
        "muted": "#92989F",
        "accent": "#55C4B0",
        "accent_hover": "#63CFBC",
        "accent_pressed": "#48B29F",
        "accent_text": "#111214",
        "success": "#78B99A",
        "btn_bg": "#282C32",
        "btn_hover": "#31363D",
        "btn_pressed": "#23272C",
        "btn_disabled_bg": "#1A1C20",
        "btn_disabled_fg": "#5C626B",
        "drop_active_bg": "#232A2B",
    },
    "light": {
        "bg": "#F4F5F7",
        "sidebar": "#EAECEF",
        "card": "#FFFFFF",
        "chip": "#F4F5F7",
        "border": "#D8DCE2",
        "divider": "#E0E3E8",
        "text": "#181B20",
        "muted": "#5F6672",
        "accent": "#2A9D8F",
        "accent_hover": "#33AD9E",
        "accent_pressed": "#23867A",
        "accent_text": "#FFFFFF",
        "success": "#2E8B57",
        "btn_bg": "#E6E9EE",
        "btn_hover": "#DCE0E7",
        "btn_pressed": "#D1D6DF",
        "btn_disabled_bg": "#ECEDF0",
        "btn_disabled_fg": "#9AA1AC",
        "drop_active_bg": "#E6F4F1",
    },
}


def build_stylesheet(theme: str = "dark") -> str:
    c = PALETTES.get(theme, PALETTES["dark"])
    return f"""
QMainWindow, QWidget#Root, QWidget#ScrollPage {{
    background-color: {c['bg']};
    color: {c['text']};
    font-family: "Inter", "Segoe UI", "Noto Sans Arabic", "Tahoma", sans-serif;
    font-size: 15px;
}}

QFrame#Sidebar {{
    background-color: {c['sidebar']};
    border-right: 1px solid {c['border']};
    border-left: 1px solid {c['border']};
}}

QFrame#HeaderBar {{
    background-color: {c['bg']};
    border-bottom: 1px solid {c['divider']};
}}

QLabel#AppTitle {{
    font-size: 20px;
    font-weight: 700;
    color: {c['text']};
}}

QLabel#AppSubtitle {{
    font-size: 14px;
    color: {c['muted']};
}}

QLabel#CardTitle {{
    font-size: 16px;
    font-weight: 600;
    color: {c['text']};
}}

QLabel#SettingTitle {{
    font-size: 15px;
    font-weight: 600;
    color: {c['text']};
}}

QLabel#MutedText {{
    font-size: 14px;
    color: {c['muted']};
}}

QLabel#FooterText {{
    font-size: 13px;
    color: {c['muted']};
}}

QFrame#Card {{
    background-color: {c['card']};
    border: 1px solid {c['border']};
    border-radius: 12px;
}}

QFrame#DropZone {{
    background-color: {c['card']};
    border: 1.5px dashed {c['border']};
    border-radius: 12px;
}}

QFrame#DropZone[dragActive="true"] {{
    background-color: {c['drop_active_bg']};
    border: 1.5px dashed {c['accent']};
}}

QFrame#FileChip {{
    background-color: {c['chip']};
    border: 1px solid {c['border']};
    border-radius: 8px;
}}

QFrame#QueueRow {{
    background-color: {c['chip']};
    border: 1px solid {c['border']};
    border-radius: 8px;
}}

QLabel#TypePill {{
    background-color: {c['btn_bg']};
    color: {c['muted']};
    border-radius: 4px;
    padding: 2px 6px;
    font-size: 10px;
    font-weight: 700;
}}

QLabel#StatusBadge[status="queued"] {{
    color: {c['muted']};
    background-color: {c['btn_bg']};
    border-radius: 6px;
    padding: 2px 8px;
    font-size: 13px;
    font-weight: 600;
}}

QLabel#StatusBadge[status="processing"] {{
    color: {c['accent']};
    background-color: rgba(85, 196, 176, 0.16);
    border-radius: 6px;
    padding: 2px 8px;
    font-size: 13px;
    font-weight: 600;
}}

QLabel#StatusBadge[status="done"] {{
    color: {c['success']};
    background-color: rgba(120, 185, 154, 0.16);
    border-radius: 6px;
    padding: 2px 8px;
    font-size: 13px;
    font-weight: 600;
}}

QLabel#StatusBadge[status="failed"] {{
    color: #E05252;
    background-color: rgba(224, 82, 82, 0.16);
    border-radius: 6px;
    padding: 2px 8px;
    font-size: 13px;
    font-weight: 600;
}}

QFrame#CompletedCard {{
    background-color: {c['card']};
    border: 1px solid {c['border']};
    border-radius: 12px;
}}

QFrame#CompletedIconWrap {{
    background-color: rgba(120, 185, 154, 0.16);
    border: 1px solid rgba(120, 185, 154, 0.35);
    border-radius: 22px;
}}

QPushButton {{
    background-color: {c['btn_bg']};
    color: {c['text']};
    border: 1px solid {c['border']};
    border-radius: 8px;
    padding: 9px 16px;
    min-height: 22px;
    font-weight: 500;
}}

QPushButton:hover {{
    background-color: {c['btn_hover']};
}}

QPushButton:pressed {{
    background-color: {c['btn_pressed']};
}}

QPushButton:disabled {{
    color: {c['btn_disabled_fg']};
    background-color: {c['btn_disabled_bg']};
    border-color: {c['border']};
}}

QToolButton#NavBtn {{
    background-color: transparent;
    color: {c['muted']};
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 8px 4px;
    font-size: 13px;
    font-weight: 600;
}}

QToolButton#NavBtn:hover {{
    background-color: {c['btn_bg']};
    color: {c['text']};
}}

QToolButton#NavBtn[active="true"] {{
    background-color: rgba(85, 196, 176, 0.16);
    color: {c['accent']};
    border: 1px solid rgba(85, 196, 176, 0.32);
}}

QPushButton#TealBtn {{
    background-color: {c['accent']};
    color: {c['accent_text']};
    border: none;
    border-radius: 8px;
    padding: 9px 18px;
    font-size: 15px;
    font-weight: 700;
}}

QPushButton#TealBtn:hover {{
    background-color: {c['accent_hover']};
}}

QPushButton#TealBtn:pressed {{
    background-color: {c['accent_pressed']};
}}

QPushButton#TealBtn:disabled {{
    background-color: {c['btn_disabled_bg']};
    color: {c['btn_disabled_fg']};
}}

QPushButton#IconBtn {{
    background-color: {c['btn_bg']};
    border: 1px solid {c['border']};
    border-radius: 8px;
    padding: 7px;
}}

QPushButton#IconBtn:hover {{
    background-color: {c['btn_hover']};
}}

QPushButton#PresetBtn {{
    padding: 5px 10px;
    font-size: 13px;
    border-radius: 6px;
}}

QPushButton#PresetBtn[active="true"] {{
    background-color: rgba(85, 196, 176, 0.16);
    color: {c['accent']};
    border-color: {c['accent']};
}}

QPushButton#GhostIconBtn {{
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 6px;
}}

QPushButton#GhostIconBtn:hover {{
    background-color: {c['card']};
    border-color: {c['border']};
}}

QComboBox, QLineEdit {{
    background-color: {c['chip']};
    color: {c['text']};
    border: 1px solid {c['border']};
    border-radius: 8px;
    padding: 7px 12px;
    min-height: 20px;
}}

QComboBox::drop-down {{
    border: none;
    width: 24px;
}}

QComboBox QAbstractItemView {{
    background-color: {c['card']};
    color: {c['text']};
    border: 1px solid {c['border']};
    selection-background-color: rgba(85, 196, 176, 0.24);
    selection-color: {c['text']};
    outline: 0;
}}

QProgressBar {{
    background-color: {c['chip']};
    border: 1px solid {c['border']};
    border-radius: 4px;
    height: 7px;
    text-align: center;
}}

QProgressBar::chunk {{
    background-color: {c['accent']};
    border-radius: 3px;
}}

QScrollArea {{
    border: none;
    background-color: {c['bg']};
}}
"""


STYLESHEET = build_stylesheet("dark")

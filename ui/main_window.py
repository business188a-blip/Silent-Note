"""
UserInterface  (class diagram)
Attributes: inputType, audioFilePath, statusMessage
ELITE UI — Glass morphism + precision gradients + micro-details
"""

import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTextEdit, QFileDialog,
    QComboBox, QFrame, QStatusBar, QTabWidget,
    QListWidget, QListWidgetItem, QMessageBox, QLineEdit,
    QSizePolicy, QSpacerItem, QScrollArea
)
from PyQt6.QtCore import Qt, QTimer, QSize
from PyQt6.QtGui import QFont, QColor, QPainter, QLinearGradient, QPen, QBrush

from core.system_controller import SystemController


STYLE = """
/* ══════════════════════════════════════════════
   BASE
══════════════════════════════════════════════ */
* { outline: none; }

QMainWindow, QWidget {
    background-color: #0c0e14;
    color: #dde3f0;
    font-family: 'Segoe UI', 'SF Pro Display', sans-serif;
    font-size: 13px;
}

/* ══════════════════════════════════════════════
   SIDEBAR
══════════════════════════════════════════════ */
QFrame#sidebar {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #0e1018,
        stop:1 #090b10
    );
    border-right: 1px solid #161b28;
}

QLabel#brand_name {
    color: #ffffff;
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 0.5px;
}
QLabel#brand_tagline {
    color: #2d3a52;
    font-size: 9px;
    letter-spacing: 3px;
    font-weight: 600;
}
QLabel#nav_group_label {
    color: #1e2a40;
    font-size: 9px;
    font-weight: 700;
    letter-spacing: 3px;
    padding-left: 20px;
}

QPushButton#nav_btn {
    background-color: transparent;
    color: #3d4f6e;
    border: none;
    border-radius: 10px;
    padding: 11px 16px;
    text-align: left;
    font-size: 13px;
    font-weight: 500;
    margin: 1px 10px;
}
QPushButton#nav_btn:hover {
    background-color: #131724;
    color: #7a90b8;
}
QPushButton#nav_btn:checked {
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 #1a2540,
        stop:1 #131c32
    );
    color: #e8eeff;
    border-left: 2px solid #4f7ef7;
    border-radius: 0px 10px 10px 0px;
    margin-left: 10px;
}

/* ══════════════════════════════════════════════
   TOPBAR
══════════════════════════════════════════════ */
QFrame#topbar {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #0e1018,
        stop:1 #0b0d14
    );
    border-bottom: 1px solid #161b28;
}

QLabel#topbar_title {
    color: #e8eeff;
    font-size: 17px;
    font-weight: 600;
    letter-spacing: 0.3px;
}
QLabel#topbar_crumb {
    color: #1e2a40;
    font-size: 13px;
}

/* ══════════════════════════════════════════════
   CARDS
══════════════════════════════════════════════ */
QFrame#card {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #131724,
        stop:1 #0f1320
    );
    border: 1px solid #1a2030;
    border-radius: 14px;
}
QFrame#card_glow {
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:1,
        stop:0 #0d1a2e,
        stop:0.5 #0f1520,
        stop:1 #0d1428
    );
    border: 1px solid #1e3060;
    border-radius: 14px;
}
QFrame#card_dark {
    background-color: #080a10;
    border: 1px solid #12182a;
    border-radius: 10px;
}
QFrame#divider_h {
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 transparent,
        stop:0.3 #161b28,
        stop:0.7 #161b28,
        stop:1 transparent
    );
    max-height: 1px;
    min-height: 1px;
}

/* ══════════════════════════════════════════════
   BUTTONS — generic
══════════════════════════════════════════════ */
QPushButton {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #1a2030,
        stop:1 #141825
    );
    color: #6a80a8;
    border: 1px solid #1e2840;
    border-radius: 9px;
    padding: 8px 18px;
    font-size: 12px;
    font-weight: 500;
}
QPushButton:hover {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #202840,
        stop:1 #1a2235
    );
    color: #a8bcd8;
    border-color: #283450;
}
QPushButton:pressed {
    background-color: #0c0e14;
    color: #8090b0;
}
QPushButton:disabled {
    color: #1e2840;
    border-color: #12182a;
    background-color: #0e1018;
}

/* ── RECORD ── */
QPushButton#btn_record {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #0f3020,
        stop:1 #0a2018
    );
    color: #2dce6a;
    border: 1px solid #165830;
    border-bottom: 2px solid #0d4020;
    border-radius: 11px;
    font-size: 13px;
    font-weight: 600;
    padding: 13px 30px;
    letter-spacing: 0.3px;
}
QPushButton#btn_record:hover {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #164028,
        stop:1 #0f3020
    );
    color: #44f08a;
    border-color: #208040;
    border-bottom-color: #155030;
}
QPushButton#btn_record:disabled {
    background-color: #091408;
    color: #1a3020;
    border-color: #0f2015;
    border-bottom-color: #0a1810;
}

/* ── STOP ── */
QPushButton#btn_stop {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #2a1010,
        stop:1 #1c0808
    );
    color: #f05050;
    border: 1px solid #581818;
    border-bottom: 2px solid #3a1010;
    border-radius: 11px;
    font-size: 13px;
    font-weight: 600;
    padding: 13px 30px;
}
QPushButton#btn_stop:hover {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #381414,
        stop:1 #281010
    );
    color: #ff7070;
    border-color: #882020;
}
QPushButton#btn_stop:disabled {
    background-color: #100808;
    color: #200808;
    border-color: #180808;
    border-bottom-color: #120808;
}

/* ── PAUSE ── */
QPushButton#btn_pause {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #201c08,
        stop:1 #161408
    );
    color: #d4a820;
    border: 1px solid #504010;
    border-bottom: 2px solid #302e08;
    border-radius: 11px;
    font-size: 13px;
    font-weight: 600;
    padding: 13px 30px;
}
QPushButton#btn_pause:hover {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #2e2810,
        stop:1 #201c08
    );
    color: #f0c840;
    border-color: #806820;
}
QPushButton#btn_pause:disabled {
    background-color: #101008;
    color: #202008;
    border-color: #181808;
    border-bottom-color: #141408;
}

/* ── EXPORT ── */
QPushButton#btn_export {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #101e3a,
        stop:1 #0a1628
    );
    color: #4f7ef7;
    border: 1px solid #1a3068;
    border-bottom: 2px solid #0e1e48;
    border-radius: 9px;
    padding: 10px 22px;
    font-weight: 600;
    font-size: 12px;
}
QPushButton#btn_export:hover {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #162848,
        stop:1 #101e38
    );
    color: #7aaeff;
    border-color: #2a4888;
}

/* ── UPLOAD ── */
QPushButton#btn_upload {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #0f2820,
        stop:1 #0a1c18
    );
    color: #30c090;
    border: 1px solid #185840;
    border-radius: 9px;
    padding: 8px 18px;
    font-weight: 500;
    font-size: 12px;
}
QPushButton#btn_upload:hover {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #163828,
        stop:1 #102820
    );
    color: #50e0b0;
    border-color: #288858;
}

/* ── SNAPSHOT ── */
QPushButton#btn_snapshot {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #1a1030,
        stop:1 #120c22
    );
    color: #9060e0;
    border: 1px solid #382060;
    border-radius: 9px;
    padding: 8px 18px;
    font-weight: 500;
    font-size: 12px;
}
QPushButton#btn_snapshot:hover {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #221440,
        stop:1 #1a1030
    );
    color: #b080ff;
    border-color: #503090;
}

/* ══════════════════════════════════════════════
   INPUTS
══════════════════════════════════════════════ */
QTextEdit {
    background-color: #080a10;
    color: #b8c8e0;
    border: 1px solid #161b28;
    border-radius: 10px;
    padding: 14px 16px;
    font-size: 13px;
    line-height: 1.8;
    selection-background-color: #1e3068;
}
QTextEdit:focus { border-color: #2a4888; }

QLineEdit {
    background-color: #080a10;
    color: #b8c8e0;
    border: 1px solid #161b28;
    border-radius: 9px;
    padding: 9px 16px;
    font-size: 13px;
}
QLineEdit:focus { border-color: #2a4888; }
QLineEdit::placeholder { color: #1e2840; }

QComboBox {
    background-color: #080a10;
    color: #6a80a8;
    border: 1px solid #161b28;
    border-radius: 9px;
    padding: 9px 14px;
    min-width: 120px;
    font-size: 12px;
    font-weight: 500;
}
QComboBox:focus { border-color: #2a4888; }
QComboBox::drop-down { border: none; width: 24px; }
QComboBox::down-arrow { width: 10px; height: 10px; }
QComboBox QAbstractItemView {
    background-color: #131724;
    color: #b8c8e0;
    border: 1px solid #1a2030;
    selection-background-color: #1e3068;
    border-radius: 10px;
    padding: 4px;
    outline: none;
}

/* ══════════════════════════════════════════════
   LIST
══════════════════════════════════════════════ */
QListWidget {
    background-color: #080a10;
    color: #6a80a8;
    border: 1px solid #161b28;
    border-radius: 10px;
    padding: 6px;
    outline: none;
    font-size: 12px;
}
QListWidget::item {
    padding: 11px 16px;
    border-radius: 8px;
    margin: 2px 2px;
    border-left: 2px solid transparent;
}
QListWidget::item:hover {
    background-color: #131724;
    color: #b8c8e0;
    border-left: 2px solid #1e2840;
}
QListWidget::item:selected {
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 #0f2248,
        stop:1 #0d1a38
    );
    color: #6090f0;
    border-left: 2px solid #4f7ef7;
}

/* ══════════════════════════════════════════════
   TABS
══════════════════════════════════════════════ */
QTabWidget::pane { border: none; background: transparent; }
QTabBar::tab { width: 0; height: 0; }

/* ══════════════════════════════════════════════
   STATUS BAR
══════════════════════════════════════════════ */
QStatusBar {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #0b0d14,
        stop:1 #090b10
    );
    color: #1e2840;
    border-top: 1px solid #12182a;
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 0.5px;
}
QStatusBar QLabel { color: #1e2840; padding: 0 8px; }

/* ══════════════════════════════════════════════
   SCROLLBAR
══════════════════════════════════════════════ */
QScrollBar:vertical {
    background: transparent;
    width: 5px;
    margin: 4px 0;
}
QScrollBar::handle:vertical {
    background-color: #1a2030;
    border-radius: 3px;
    min-height: 32px;
}
QScrollBar::handle:vertical:hover { background-color: #283450; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal { height: 5px; }
QScrollBar::handle:horizontal {
    background-color: #1a2030;
    border-radius: 3px;
}

/* ══════════════════════════════════════════════
   LABELS
══════════════════════════════════════════════ */
QLabel#section_hdr {
    color: #283450;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2.5px;
}
QLabel#page_title {
    color: #e8eeff;
    font-size: 18px;
    font-weight: 600;
    letter-spacing: 0.2px;
}

/* Status chips */
QLabel#chip_idle {
    background-color: #131724;
    color: #2d3a52;
    border: 1px solid #1a2030;
    border-radius: 20px;
    padding: 5px 14px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.5px;
}
QLabel#chip_rec {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #0c3018,stop:1 #0a2810);
    color: #30d860;
    border: 1px solid #186030;
    border-radius: 20px;
    padding: 5px 14px;
    font-size: 11px;
    font-weight: 600;
}
QLabel#chip_pause {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #201c08,stop:1 #181808);
    color: #d4a820;
    border: 1px solid #504010;
    border-radius: 20px;
    padding: 5px 14px;
    font-size: 11px;
    font-weight: 600;
}
QLabel#chip_proc {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #0e1e3a,stop:1 #0a1630);
    color: #4f7ef7;
    border: 1px solid #1e3868;
    border-radius: 20px;
    padding: 5px 14px;
    font-size: 11px;
    font-weight: 600;
}
QLabel#chip_done {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #0c3018,stop:1 #0a2810);
    color: #30d860;
    border: 1px solid #186030;
    border-radius: 20px;
    padding: 5px 14px;
    font-size: 11px;
    font-weight: 600;
}
QLabel#chip_err {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #280c0c,stop:1 #1c0808);
    color: #f05050;
    border: 1px solid #581818;
    border-radius: 20px;
    padding: 5px 14px;
    font-size: 11px;
    font-weight: 600;
}

/* Stat cards */
QLabel#stat_value {
    color: #4f7ef7;
    font-size: 28px;
    font-weight: 700;
    letter-spacing: -1px;
}
QLabel#stat_label {
    color: #1e2840;
    font-size: 9px;
    font-weight: 700;
    letter-spacing: 2px;
}

/* Icon badge */
QLabel#icon_badge {
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:1,
        stop:0 #3060e0,
        stop:1 #2040c0
    );
    color: white;
    border-radius: 12px;
    font-weight: 700;
    font-size: 14px;
}

/* Lang badge */
QLabel#lang_pill {
    background-color: #0f1520;
    color: #2d4068;
    border: 1px solid #161b28;
    border-radius: 6px;
    padding: 3px 10px;
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 1px;
}

/* Word count badge */
QLabel#wc_badge {
    background-color: #0f1520;
    color: #283850;
    border: 1px solid #161b28;
    border-radius: 6px;
    padding: 3px 10px;
    font-size: 10px;
    font-weight: 600;
}
"""


class UserInterface(QMainWindow):
    def __init__(self):
        super().__init__()
        self.inputType: str      = "microphone"
        self.audioFilePath: str  = ""
        self.statusMessage: str  = "Ready"

        self.controller          = SystemController(ui=self)
        self._is_recording       = False
        self._is_paused          = False
        self._current_meeting_id = None
        self._record_secs        = 0

        self._timer = QTimer()
        self._timer.timeout.connect(self._tick)
        self._pulse_timer = QTimer()
        self._pulse_timer.timeout.connect(self._pulse)
        self._pulse_state = True
        self._dot_count   = 0

        # Voice command listener
        self._vc_listener = None
        self._vc_active   = False

        self._build_ui()
        self.setStyleSheet(STYLE)

    # ── Build ──────────────────────────────────────────────────────────────
    def _build_ui(self):
        self.setWindowTitle("SilentNote — Offline Minutes Generator")
        self.setMinimumSize(1200, 720)
        self.resize(1500, 900)

        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._sidebar())
        root.addWidget(self._main_area(), stretch=1)

        sb = QStatusBar()
        self.setStatusBar(sb)
        dot = QLabel("◆")
        dot.setStyleSheet("color: #4f7ef7; padding: 0 4px; font-size: 8px;")
        sb.addWidget(dot)
        sb.addWidget(QLabel("SilentNote"))
        sep = QLabel("·")
        sep.setStyleSheet("color: #1e2840;")
        sb.addWidget(sep)
        self._status_label = QLabel("Ready")
        sb.addWidget(self._status_label)
        self._duration_label = QLabel("")
        self._duration_label.setStyleSheet("color: #2d4068; font-weight: 600;")
        sb.addPermanentWidget(self._duration_label)
        sb.addPermanentWidget(QLabel("Offline  ·  GCUF 2026  ·  v1.0"))

    # ── Sidebar ────────────────────────────────────────────────────────────
    def _sidebar(self) -> QFrame:
        sb = QFrame()
        sb.setObjectName("sidebar")
        sb.setFixedWidth(230)
        lay = QVBoxLayout(sb)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        # Brand
        brand = QWidget()
        brand.setFixedHeight(86)
        brand.setStyleSheet("""
            background: qlineargradient(
                x1:0,y1:0,x2:0,y2:1,
                stop:0 #10141e, stop:1 #0d1018
            );
            border-bottom: 1px solid #161b28;
        """)
        bl = QHBoxLayout(brand)
        bl.setContentsMargins(18, 0, 18, 0)
        bl.setSpacing(12)

        icon = QLabel("SN")
        icon.setObjectName("icon_badge")
        icon.setFixedSize(42, 42)
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bl.addWidget(icon)

        txt = QVBoxLayout()
        txt.setSpacing(3)
        name = QLabel("SilentNote")
        name.setObjectName("brand_name")
        txt.addWidget(name)
        tag = QLabel("OFFLINE MINUTES GENERATOR")
        tag.setObjectName("brand_tagline")
        txt.addWidget(tag)
        bl.addLayout(txt)
        lay.addWidget(brand)

        lay.addSpacing(18)

        # Nav group
        ng = QLabel("WORKSPACE")
        ng.setObjectName("nav_group_label")
        ng.setContentsMargins(20, 0, 0, 0)
        lay.addWidget(ng)
        lay.addSpacing(6)

        icons = ["🎙", "📝", "✨", "📊"]
        labels = ["  Recording", "  Transcript", "  Summary", "  Dashboard"]
        fns    = [self._show_recording_tab, self._show_transcript_tab,
                  self._show_summary_tab,   self._show_dashboard]

        self._nav_buttons = []
        for ic, lb, fn in zip(icons, labels, fns):
            btn = QPushButton(ic + lb)
            btn.setObjectName("nav_btn")
            btn.setCheckable(True)
            btn.setFixedHeight(44)
            btn.clicked.connect(fn)
            lay.addWidget(btn)
            self._nav_buttons.append(btn)
        self._nav_buttons[0].setChecked(True)

        lay.addStretch()

        # Bottom
        div = QFrame()
        div.setFixedHeight(1)
        div.setStyleSheet("background-color: #161b28;")
        lay.addWidget(div)

        bot = QWidget()
        bot.setStyleSheet("""
            background: qlineargradient(
                x1:0,y1:0,x2:0,y2:1,
                stop:0 #0d1018, stop:1 #090b10
            );
        """)
        bl2 = QVBoxLayout(bot)
        bl2.setContentsMargins(16, 14, 16, 18)
        bl2.setSpacing(8)

        ll = QLabel("INPUT LANGUAGE")
        ll.setObjectName("section_hdr")
        bl2.addWidget(ll)

        self._lang_combo = QComboBox()
        self._lang_combo.addItems(["Auto Detect", "English", "Urdu", "Punjabi"])
        bl2.addWidget(self._lang_combo)
        lay.addWidget(bot)
        return sb

    # ── Main area ──────────────────────────────────────────────────────────
    def _main_area(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        lay.addWidget(self._topbar())
        self._tabs = QTabWidget()
        self._tabs.tabBar().hide()
        self._tabs.addTab(self._tab_recording(),  "r")
        self._tabs.addTab(self._tab_transcript(), "t")
        self._tabs.addTab(self._tab_summary(),    "s")
        self._tabs.addTab(self._tab_dashboard(),  "d")
        lay.addWidget(self._tabs, stretch=1)
        return w

    def _topbar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("topbar")
        bar.setFixedHeight(60)
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(28, 0, 20, 0)
        lay.setSpacing(14)

        self._page_title = QLabel("Recording")
        self._page_title.setObjectName("page_title")
        lay.addWidget(self._page_title)

        lay.addStretch()

        up = QPushButton("↑  Upload Audio")
        up.setObjectName("btn_upload")
        up.setFixedHeight(36)
        up.clicked.connect(self._upload_audio)
        lay.addWidget(up)

        sn = QPushButton("📷  Snapshot")
        sn.setObjectName("btn_snapshot")
        sn.setFixedHeight(36)
        sn.clicked.connect(self._capture_snapshot)
        lay.addWidget(sn)
        return bar

    # ── Tab: Recording ─────────────────────────────────────────────────────
    def _tab_recording(self) -> QWidget:
        tab = QWidget()
        lay = QVBoxLayout(tab)
        lay.setContentsMargins(28, 22, 28, 18)
        lay.setSpacing(16)

        # Controls card
        ctrl = QFrame()
        ctrl.setObjectName("card_glow")
        cl = QVBoxLayout(ctrl)
        cl.setContentsMargins(24, 20, 24, 20)
        cl.setSpacing(16)

        # Header
        hdr = QHBoxLayout()
        hl = QLabel("RECORDING CONTROLS")
        hl.setObjectName("section_hdr")
        hdr.addWidget(hl)
        hdr.addStretch()
        self._rec_chip = QLabel("● Idle")
        self._rec_chip.setObjectName("chip_idle")
        hdr.addWidget(self._rec_chip)
        cl.addLayout(hdr)

        # Divider
        dv = QFrame(); dv.setObjectName("divider_h")
        cl.addWidget(dv)

        # Buttons row
        br = QHBoxLayout()
        br.setSpacing(10)

        self._btn_record = QPushButton("▶  Start Recording")
        self._btn_record.setObjectName("btn_record")
        self._btn_record.setFixedHeight(48)
        self._btn_record.clicked.connect(self._start_recording)
        br.addWidget(self._btn_record)

        self._btn_pause = QPushButton("⏸  Pause")
        self._btn_pause.setObjectName("btn_pause")
        self._btn_pause.setFixedHeight(48)
        self._btn_pause.setEnabled(False)
        self._btn_pause.clicked.connect(self._pause_recording)
        br.addWidget(self._btn_pause)

        self._btn_stop = QPushButton("■  Stop")
        self._btn_stop.setObjectName("btn_stop")
        self._btn_stop.setFixedHeight(48)
        self._btn_stop.setEnabled(False)
        self._btn_stop.clicked.connect(self._stop_recording)
        br.addWidget(self._btn_stop)

        br.addStretch()

        # Voice command toggle
        vc_col = QVBoxLayout()
        vc_col.setSpacing(4)
        vc_lbl = QLabel("VOICE COMMANDS")
        vc_lbl.setObjectName("section_hdr")
        vc_col.addWidget(vc_lbl)
        self._btn_vc = QPushButton("🎤  Enable")
        self._btn_vc.setCheckable(True)
        self._btn_vc.setFixedHeight(40)
        self._btn_vc.setFixedWidth(130)
        self._btn_vc.setStyleSheet("""
            QPushButton {
                background-color: #0d1018;
                color: #3a4a68;
                border: 1px solid #161b28;
                border-radius: 8px;
                font-size: 12px;
                font-weight: 500;
            }
            QPushButton:checked {
                background-color: #0a1e10;
                color: #34d058;
                border: 1px solid #165830;
            }
            QPushButton:hover { border-color: #283450; color: #6a80a8; }
        """)
        self._btn_vc.clicked.connect(self._toggle_voice_commands)
        vc_col.addWidget(self._btn_vc)
        br.addLayout(vc_col)

        # Title input
        tl = QVBoxLayout()
        tl.setSpacing(4)
        tlbl = QLabel("MEETING TITLE")
        tlbl.setObjectName("section_hdr")
        tl.addWidget(tlbl)
        self._title_input = QLineEdit()
        self._title_input.setPlaceholderText("e.g. Sprint Planning Q2")
        self._title_input.setFixedWidth(220)
        self._title_input.setFixedHeight(40)
        tl.addWidget(self._title_input)
        br.addLayout(tl)

        cl.addLayout(br)
        lay.addWidget(ctrl)

        # Live transcript card
        tc = QFrame()
        tc.setObjectName("card")
        tlay = QVBoxLayout(tc)
        tlay.setContentsMargins(20, 16, 20, 16)
        tlay.setSpacing(12)

        th = QHBoxLayout()
        thl = QLabel("LIVE TRANSCRIPT")
        thl.setObjectName("section_hdr")
        th.addWidget(thl)
        th.addStretch()
        self._wc_badge = QLabel("0 words")
        self._wc_badge.setObjectName("wc_badge")
        th.addWidget(self._wc_badge)
        tlay.addLayout(th)

        self._live_transcript = QTextEdit()
        self._live_transcript.setReadOnly(True)
        self._live_transcript.setPlaceholderText(
            "Your transcript will stream here in real-time as you speak...\n\n"
            "Press  ▶ Start Recording  to begin capturing audio."
        )
        tlay.addWidget(self._live_transcript)
        lay.addWidget(tc, stretch=1)

        # Export row
        er = QHBoxLayout()
        er.setSpacing(10)
        el = QLabel("EXPORT FORMAT")
        el.setObjectName("section_hdr")
        er.addWidget(el)
        self._export_fmt = QComboBox()
        self._export_fmt.addItems(["PDF", "DOCX", "JSON"])
        self._export_fmt.setFixedHeight(38)
        er.addWidget(self._export_fmt)
        bex = QPushButton("↓  Export Minutes")
        bex.setObjectName("btn_export")
        bex.setFixedHeight(38)
        bex.clicked.connect(self._export_minutes)
        er.addWidget(bex)
        er.addStretch()
        lay.addLayout(er)
        return tab

    # ── Tab: Transcript ────────────────────────────────────────────────────
    def _tab_transcript(self) -> QWidget:
        tab = QWidget()
        lay = QVBoxLayout(tab)
        lay.setContentsMargins(28, 22, 28, 18)
        lay.setSpacing(12)
        hdr = QHBoxLayout()
        hl = QLabel("FULL TRANSCRIPT")
        hl.setObjectName("section_hdr")
        hdr.addWidget(hl)
        hdr.addStretch()
        self._trans_wc = QLabel("0 words")
        self._trans_wc.setObjectName("wc_badge")
        hdr.addWidget(self._trans_wc)
        lay.addLayout(hdr)
        self._full_transcript = QTextEdit()
        self._full_transcript.setReadOnly(True)
        self._full_transcript.setPlaceholderText(
            "Full transcript will appear here after processing completes..."
        )
        lay.addWidget(self._full_transcript, stretch=1)
        return tab

    # ── Tab: Summary ───────────────────────────────────────────────────────
    def _tab_summary(self) -> QWidget:
        tab = QWidget()
        main_lay = QVBoxLayout(tab)
        main_lay.setContentsMargins(28, 22, 28, 18)
        main_lay.setSpacing(14)

        # ── Emotion bar (top) ──────────────────────────────────────────────
        self._emotion_card = QFrame()
        self._emotion_card.setObjectName("card")
        self._emotion_card.setFixedHeight(80)
        el = QHBoxLayout(self._emotion_card)
        el.setContentsMargins(20, 12, 20, 12)
        el.setSpacing(20)

        tone_col = QVBoxLayout()
        tone_col.setSpacing(2)
        tone_top = QHBoxLayout()
        self._emotion_icon  = QLabel("😐")
        self._emotion_icon.setStyleSheet("font-size: 22px;")
        tone_top.addWidget(self._emotion_icon)
        self._emotion_label = QLabel("Neutral")
        self._emotion_label.setStyleSheet(
            "color: #6b7280; font-size: 14px; font-weight: 700;"
        )
        tone_top.addWidget(self._emotion_label)
        tone_top.addStretch()
        tone_col.addLayout(tone_top)
        self._emotion_tone = QLabel("Awaiting analysis...")
        self._emotion_tone.setObjectName("section_hdr")
        tone_col.addWidget(self._emotion_tone)
        el.addLayout(tone_col)

        # Score pills row
        self._emotion_pills = QHBoxLayout()
        self._emotion_pills.setSpacing(8)
        el.addLayout(self._emotion_pills)
        el.addStretch()
        main_lay.addWidget(self._emotion_card)

        # ── Summary + Action Items (below) ────────────────────────────────
        bottom = QHBoxLayout()
        bottom.setSpacing(16)

        lc = QFrame()
        lc.setObjectName("card")
        ll = QVBoxLayout(lc)
        ll.setContentsMargins(20, 16, 20, 16)
        ll.setSpacing(12)
        sl = QLabel("MEETING SUMMARY")
        sl.setObjectName("section_hdr")
        ll.addWidget(sl)
        dv = QFrame(); dv.setObjectName("divider_h")
        ll.addWidget(dv)
        self._summary_text = QTextEdit()
        self._summary_text.setReadOnly(True)
        self._summary_text.setPlaceholderText(
            "AI-generated meeting summary will appear here after processing..."
        )
        ll.addWidget(self._summary_text, stretch=1)
        bottom.addWidget(lc, stretch=3)

        rc = QFrame()
        rc.setObjectName("card")
        rl = QVBoxLayout(rc)
        rl.setContentsMargins(20, 16, 20, 16)
        rl.setSpacing(12)
        al = QLabel("ACTION ITEMS")
        al.setObjectName("section_hdr")
        rl.addWidget(al)
        dv2 = QFrame(); dv2.setObjectName("divider_h")
        rl.addWidget(dv2)
        self._action_list = QListWidget()
        rl.addWidget(self._action_list, stretch=1)
        bottom.addWidget(rc, stretch=2)

        main_lay.addLayout(bottom, stretch=1)
        return tab

    # ── Tab: Dashboard ─────────────────────────────────────────────────────
    def _tab_dashboard(self) -> QWidget:
        tab = QWidget()
        lay = QVBoxLayout(tab)
        lay.setContentsMargins(28, 22, 28, 18)
        lay.setSpacing(14)

        # ── Stats row ──────────────────────────────────────────────────────
        stats = QHBoxLayout()
        stats.setSpacing(12)
        self._stat_total = self._stat_card("TOTAL SESSIONS", "0")
        self._stat_today = self._stat_card("TODAY",          "0")
        self._stat_words = self._stat_card("TOTAL WORDS",    "—")
        stats.addWidget(self._stat_total)
        stats.addWidget(self._stat_today)
        stats.addWidget(self._stat_words)
        stats.addStretch()
        lay.addLayout(stats)

        # ── Search + refresh ───────────────────────────────────────────────
        sr = QHBoxLayout()
        sr.setSpacing(10)
        self._search_box = QLineEdit()
        self._search_box.setPlaceholderText("Search by title, transcript or summary...")
        self._search_box.setFixedHeight(38)
        self._search_box.textChanged.connect(self._search_meetings)
        sr.addWidget(self._search_box)
        btn_r = QPushButton("↺  Refresh")
        btn_r.setFixedHeight(38)
        btn_r.clicked.connect(self._load_dashboard)
        sr.addWidget(btn_r)
        lay.addLayout(sr)

        # ── Master / Detail split ──────────────────────────────────────────
        split = QHBoxLayout()
        split.setSpacing(14)

        # LEFT — session list
        left = QFrame()
        left.setObjectName("card")
        left.setFixedWidth(340)
        ll = QVBoxLayout(left)
        ll.setContentsMargins(0, 0, 0, 0)
        ll.setSpacing(0)

        list_hdr = QWidget()
        list_hdr.setStyleSheet("background: transparent; border-bottom: 1px solid #161b28;")
        list_hdr.setFixedHeight(40)
        lhlay = QHBoxLayout(list_hdr)
        lhlay.setContentsMargins(16, 0, 16, 0)
        lh_lbl = QLabel("SESSION HISTORY")
        lh_lbl.setObjectName("section_hdr")
        lhlay.addWidget(lh_lbl)
        lhlay.addStretch()
        self._session_count = QLabel("0 sessions")
        self._session_count.setObjectName("wc_badge")
        lhlay.addWidget(self._session_count)
        ll.addWidget(list_hdr)

        self._meeting_list = QListWidget()
        self._meeting_list.setStyleSheet("""
            QListWidget {
                border: none;
                border-radius: 0px;
                background: transparent;
            }
        """)
        self._meeting_list.itemClicked.connect(self._on_meeting_clicked)
        self._meeting_list.itemDoubleClicked.connect(self._open_meeting)
        ll.addWidget(self._meeting_list, stretch=1)
        split.addWidget(left)

        # RIGHT — detail panel
        right = QFrame()
        right.setObjectName("card")
        rl = QVBoxLayout(right)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(0)

        # Detail header
        detail_hdr = QWidget()
        detail_hdr.setFixedHeight(52)
        detail_hdr.setStyleSheet("background: transparent; border-bottom: 1px solid #161b28;")
        dhlay = QHBoxLayout(detail_hdr)
        dhlay.setContentsMargins(20, 0, 16, 0)
        dhlay.setSpacing(10)
        self._detail_title = QLabel("Select a session")
        self._detail_title.setStyleSheet("color: #6a80a8; font-size: 14px; font-weight: 600;")
        dhlay.addWidget(self._detail_title)
        dhlay.addStretch()

        # Action buttons for selected meeting
        self._btn_open = QPushButton("Open →")
        self._btn_open.setObjectName("btn_export")
        self._btn_open.setFixedHeight(32)
        self._btn_open.setEnabled(False)
        self._btn_open.clicked.connect(self._open_selected)
        dhlay.addWidget(self._btn_open)

        self._btn_delete = QPushButton("Delete")
        self._btn_delete.setFixedHeight(32)
        self._btn_delete.setStyleSheet("""
            QPushButton {
                background-color: #1a0808;
                color: #884040;
                border: 1px solid #2a1010;
                border-radius: 8px;
                padding: 4px 14px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #280c0c;
                color: #f05050;
                border-color: #581818;
            }
            QPushButton:disabled { color: #1a0808; border-color: #120808; }
        """)
        self._btn_delete.setEnabled(False)
        self._btn_delete.clicked.connect(self._delete_selected)
        dhlay.addWidget(self._btn_delete)
        rl.addWidget(detail_hdr)

        # Detail body — meta info + summary preview
        detail_body = QWidget()
        detail_body.setStyleSheet("background: transparent;")
        db_lay = QVBoxLayout(detail_body)
        db_lay.setContentsMargins(20, 16, 20, 16)
        db_lay.setSpacing(14)

        # Meta row
        meta_row = QHBoxLayout()
        meta_row.setSpacing(12)
        self._detail_date  = self._meta_pill("DATE",     "—")
        self._detail_lang  = self._meta_pill("LANGUAGE", "—")
        self._detail_words = self._meta_pill("WORDS",    "—")
        self._detail_dur   = self._meta_pill("DURATION", "—")
        meta_row.addWidget(self._detail_date)
        meta_row.addWidget(self._detail_lang)
        meta_row.addWidget(self._detail_words)
        meta_row.addWidget(self._detail_dur)
        meta_row.addStretch()
        db_lay.addLayout(meta_row)

        dv = QFrame(); dv.setObjectName("divider_h")
        db_lay.addWidget(dv)

        # Summary preview
        sum_lbl = QLabel("SUMMARY PREVIEW")
        sum_lbl.setObjectName("section_hdr")
        db_lay.addWidget(sum_lbl)
        self._detail_summary = QTextEdit()
        self._detail_summary.setReadOnly(True)
        self._detail_summary.setPlaceholderText(
            "Click a session on the left to preview its summary here..."
        )
        self._detail_summary.setMaximumHeight(160)
        db_lay.addWidget(self._detail_summary)

        dv2 = QFrame(); dv2.setObjectName("divider_h")
        db_lay.addWidget(dv2)

        # Action items preview
        act_lbl = QLabel("ACTION ITEMS")
        act_lbl.setObjectName("section_hdr")
        db_lay.addWidget(act_lbl)
        self._detail_actions = QListWidget()
        self._detail_actions.setMaximumHeight(160)
        self._detail_actions.setStyleSheet("""
            QListWidget { border: none; background: transparent; }
            QListWidget::item { padding: 6px 10px; border-radius: 6px; }
            QListWidget::item:hover { background-color: #131724; }
        """)
        db_lay.addWidget(self._detail_actions)

        db_lay.addStretch()

        # Export from detail panel
        exp_row = QHBoxLayout()
        exp_row.setSpacing(8)
        exp_lbl = QLabel("EXPORT")
        exp_lbl.setObjectName("section_hdr")
        exp_row.addWidget(exp_lbl)
        self._detail_fmt = QComboBox()
        self._detail_fmt.addItems(["PDF", "DOCX", "JSON"])
        self._detail_fmt.setFixedHeight(34)
        exp_row.addWidget(self._detail_fmt)
        self._btn_detail_export = QPushButton("↓  Export")
        self._btn_detail_export.setObjectName("btn_export")
        self._btn_detail_export.setFixedHeight(34)
        self._btn_detail_export.setEnabled(False)
        self._btn_detail_export.clicked.connect(self._export_from_detail)
        exp_row.addWidget(self._btn_detail_export)
        exp_row.addStretch()
        db_lay.addLayout(exp_row)

        rl.addWidget(detail_body, stretch=1)
        split.addWidget(right, stretch=1)
        lay.addLayout(split, stretch=1)
        return tab

    def _meta_pill(self, label: str, value: str) -> QFrame:
        pill = QFrame()
        pill.setObjectName("card_dark")
        pl = QVBoxLayout(pill)
        pl.setContentsMargins(12, 8, 12, 8)
        pl.setSpacing(2)
        lbl = QLabel(label)
        lbl.setObjectName("stat_label")
        pl.addWidget(lbl)
        val = QLabel(value)
        val.setStyleSheet("color: #6a80a8; font-size: 13px; font-weight: 600;")
        pl.addWidget(val)
        pill.setProperty("val_label", val)
        return pill

    def _set_meta_pill(self, pill: QFrame, value: str):
        pill.property("val_label").setText(value)

    def _stat_card(self, label: str, value: str) -> QFrame:
        card = QFrame()
        card.setObjectName("card")
        card.setFixedSize(182, 84)
        cl = QVBoxLayout(card)
        cl.setContentsMargins(18, 12, 18, 12)
        cl.setSpacing(2)
        lbl = QLabel(label)
        lbl.setObjectName("stat_label")
        cl.addWidget(lbl)
        val = QLabel(value)
        val.setObjectName("stat_value")
        cl.addWidget(val)
        return card

    # ── Navigation ─────────────────────────────────────────────────────────
    def _set_nav(self, index: int, title: str):
        for i, b in enumerate(self._nav_buttons):
            b.setChecked(i == index)
        self._tabs.setCurrentIndex(index)
        self._page_title.setText(title)

    def _show_recording_tab(self):  self._set_nav(0, "Recording")
    def _show_transcript_tab(self): self._set_nav(1, "Transcript")
    def _show_summary_tab(self):    self._set_nav(2, "Summary")
    def _show_dashboard(self):
        self._set_nav(3, "Dashboard")
        self._load_dashboard()

    # ── Recording ──────────────────────────────────────────────────────────
    def _set_chip(self, name: str, text: str):
        self._rec_chip.setObjectName(name)
        self._rec_chip.setText(text)
        self._rec_chip.setStyle(self._rec_chip.style())

    def _start_recording(self):
        self._is_recording = True
        self._is_paused    = False
        self._record_secs  = 0
        self._live_transcript.clear()
        self._btn_record.setEnabled(False)
        self._btn_pause.setEnabled(True)
        self._btn_stop.setEnabled(True)
        self._timer.start(1000)
        self._pulse_timer.start(800)
        self._set_chip("chip_rec", "● Recording")
        self.controller.start_recording()

    def _pause_recording(self):
        if not self._is_paused:
            self._is_paused = True
            self._btn_pause.setText("▶  Resume")
            self._pulse_timer.stop()
            self._timer.stop()
            self._set_chip("chip_pause", "⏸ Paused")
            self.controller.pause_recording()
        else:
            self._is_paused = False
            self._btn_pause.setText("⏸  Pause")
            self._pulse_timer.start(800)
            self._timer.start(1000)
            self._set_chip("chip_rec", "● Recording")
            self.controller.audio_input.resume()

    def _stop_recording(self):
        self._is_recording = False
        self._timer.stop()
        self._pulse_timer.stop()
        self._btn_record.setEnabled(True)
        self._btn_pause.setEnabled(False)
        self._btn_stop.setEnabled(False)
        self._btn_pause.setText("⏸  Pause")
        self._set_chip("chip_proc", "⚙ Processing")
        self.controller.stop_recording(duration_sec=self._record_secs)

    def _pulse(self):
        self._pulse_state = not self._pulse_state
        t = "● Recording" if self._pulse_state else "  Recording"
        self._rec_chip.setText(t)

    def _tick(self):
        self._record_secs += 1
        h = self._record_secs // 3600
        m = (self._record_secs % 3600) // 60
        s = self._record_secs % 60
        self._duration_label.setText(f"  {h:02d}:{m:02d}:{s:02d}")

    # ── Actions ────────────────────────────────────────────────────────────
    def _toggle_voice_commands(self):
        """Enable/disable voice command listener."""
        if self._btn_vc.isChecked():
            try:
                from core.voice_commands import VoiceCommandListener
                self._vc_listener = VoiceCommandListener()
                self._vc_listener.command_detected.connect(self._on_voice_command)
                self._vc_listener.status_changed.connect(self.on_status_change)
                self._vc_listener.start()
                self._btn_vc.setText("🎤  Active")
                self._vc_active = True
            except Exception as e:
                self._btn_vc.setChecked(False)
                QMessageBox.warning(self, "Voice Commands",
                    f"Could not start voice commands:\n{e}")
        else:
            if self._vc_listener:
                self._vc_listener.stop()
                self._vc_listener = None
            self._btn_vc.setText("🎤  Enable")
            self._vc_active = False
            self.on_status_change("Voice commands disabled")

    def _on_voice_command(self, command: str):
        """Handle detected voice command — schedule on main thread."""
        QTimer.singleShot(0, lambda: self._exec_voice_cmd(command))

    def _exec_voice_cmd(self, command: str):
        """Execute voice command on main thread."""
        self.on_status_change(f"Voice command: {command}")
        if command == "start" and not self._is_recording:
            self._start_recording()
        elif command == "stop" and self._is_recording:
            self._stop_recording()
        elif command in ("pause", "resume") and self._is_recording:
            self._pause_recording()
        elif command == "snapshot":
            self._capture_snapshot()

    def _upload_audio(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Upload Audio File", "",
            "Audio Files (*.wav *.mp3 *.m4a *.ogg *.flac)"
        )
        if path:
            self.audioFilePath = path
            self.inputType = "file"
            self.on_status_change(f"Loading: {os.path.basename(path)}")
            self.controller.upload_audio_file(path)

    def _capture_snapshot(self):
        path = self.controller.capture_snapshot()
        if path:
            self.on_status_change(f"Snapshot: {os.path.basename(path)}")

    def _export_minutes(self):
        if not self._current_meeting_id:
            QMessageBox.warning(self, "No Session", "Please record a meeting first.")
            return
        fmt = self._export_fmt.currentText().lower()
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Minutes", f"minutes.{fmt}",
            f"{fmt.upper()} Files (*.{fmt})"
        )
        if path:
            self.controller.export_minutes(self._current_meeting_id, fmt, path)
            QMessageBox.information(self, "Exported", f"Saved to:\n{path}")

    def _load_dashboard(self):
        meetings = self.controller.db.get_all_meetings()
        self._meeting_list.clear()
        total_words = 0

        from datetime import date
        today_str = date.today().strftime("%Y-%m-%d")
        today_count = 0

        for m in meetings:
            # Build list item with date + title
            date_str = m["date"][:10] if m["date"] else "—"
            title    = m["title"] or "Untitled"
            lang     = m["language"].upper() if m["language"] else "EN"

            item = QListWidgetItem()
            item.setText(f"  {title}\n  {date_str}  ·  {lang}")
            item.setData(Qt.ItemDataRole.UserRole, m["id"])
            self._meeting_list.addItem(item)

            if date_str == today_str:
                today_count += 1

        # Update stats
        def _sv(card, v):
            for l in card.findChildren(QLabel):
                if l.objectName() == "stat_value":
                    l.setText(str(v))
                    break

        _sv(self._stat_total, len(meetings))
        _sv(self._stat_today, today_count)
        _sv(self._stat_words, "—")
        self._session_count.setText(f"{len(meetings)} sessions")

    def _search_meetings(self, query: str):
        if not query.strip():
            self._load_dashboard()
            return
        results = self.controller.db.search_meetings(query)
        self._meeting_list.clear()
        for m in results:
            date_str = m["date"][:10] if m.get("date") else "—"
            item = QListWidgetItem(f"  {m['title'] or 'Untitled'}\n  {date_str}")
            item.setData(Qt.ItemDataRole.UserRole, m["id"])
            self._meeting_list.addItem(item)
        self._session_count.setText(f"{len(results)} results")

    def _on_meeting_clicked(self, item: QListWidgetItem):
        """Single click — load detail panel."""
        meeting_id = item.data(Qt.ItemDataRole.UserRole)
        minutes = self.controller.db.get_meeting(meeting_id)
        if not minutes:
            return

        self._selected_meeting_id = meeting_id

        # Update header
        self._detail_title.setText(minutes.title or "Untitled")
        self._detail_title.setStyleSheet("color: #dde3f0; font-size: 14px; font-weight: 600;")

        # Meta pills
        self._set_meta_pill(self._detail_date,  minutes.date[:10] if minutes.date else "—")
        self._set_meta_pill(self._detail_lang,  minutes.language.upper() if minutes.language else "EN")
        wc = len(minutes.transcript.split()) if minutes.transcript else 0
        self._set_meta_pill(self._detail_words, f"{wc:,}")
        dur = minutes.duration_sec
        if dur and dur > 0:
            h, rem = divmod(dur, 3600)
            m2, s2 = divmod(rem, 60)
            if h > 0:
                dur_str = f"{h}h {m2:02d}m {s2:02d}s"
            elif m2 > 0:
                dur_str = f"{m2}m {s2:02d}s"
            else:
                dur_str = f"{s2}s"
            self._set_meta_pill(self._detail_dur, dur_str)
        else:
            self._set_meta_pill(self._detail_dur, "—")

        # Summary preview
        self._detail_summary.setPlainText(minutes.summary or "No summary available.")

        # Action items
        self._detail_actions.clear()
        if minutes.action_items:
            for a in minutes.action_items:
                self._detail_actions.addItem(f"  →  {a}")
        else:
            self._detail_actions.addItem("  No action items found.")

        # Enable buttons
        self._btn_open.setEnabled(True)
        self._btn_delete.setEnabled(True)
        self._btn_detail_export.setEnabled(True)

        # Update total words stat
        def _sv(card, v):
            for l in card.findChildren(QLabel):
                if l.objectName() == "stat_value":
                    l.setText(str(v))
                    break
        _sv(self._stat_words, f"{wc:,}")

    def _open_selected(self):
        if hasattr(self, "_selected_meeting_id"):
            self._open_meeting_by_id(self._selected_meeting_id)

    def _delete_selected(self):
        if not hasattr(self, "_selected_meeting_id"):
            return
        reply = QMessageBox.question(
            self, "Delete Session",
            "Are you sure you want to permanently delete this session?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.controller.db.delete_meeting(self._selected_meeting_id)
            self._selected_meeting_id = None
            self._detail_title.setText("Select a session")
            self._detail_title.setStyleSheet("color: #6a80a8; font-size: 14px; font-weight: 600;")
            self._detail_summary.clear()
            self._detail_actions.clear()
            self._btn_open.setEnabled(False)
            self._btn_delete.setEnabled(False)
            self._btn_detail_export.setEnabled(False)
            for pill in [self._detail_date, self._detail_lang,
                         self._detail_words, self._detail_dur]:
                self._set_meta_pill(pill, "—")
            self._load_dashboard()

    def _export_from_detail(self):
        if not hasattr(self, "_selected_meeting_id"):
            return
        fmt = self._detail_fmt.currentText().lower()
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Minutes", f"minutes.{fmt}",
            f"{fmt.upper()} Files (*.{fmt})"
        )
        if path:
            self.controller.export_minutes(self._selected_meeting_id, fmt, path)
            QMessageBox.information(self, "Exported", f"Saved to:\n{path}")

    def _open_meeting(self, item: QListWidgetItem):
        meeting_id = item.data(Qt.ItemDataRole.UserRole)
        self._open_meeting_by_id(meeting_id)

    def _open_meeting_by_id(self, meeting_id: int):
        minutes = self.controller.db.get_meeting(meeting_id)
        if minutes:
            self._current_meeting_id = meeting_id
            self._full_transcript.setPlainText(minutes.transcript)
            self._summary_text.setPlainText(minutes.summary)
            self._action_list.clear()
            for a in minutes.action_items:
                self._action_list.addItem(f"  →  {a}")
            wc = len(minutes.transcript.split())
            self._trans_wc.setText(f"{wc} words")
            self._show_summary_tab()

    # ── Callbacks ──────────────────────────────────────────────────────────
    def on_emotion_ready(self, result):
        """Update emotion panel in Summary tab."""
        from ai.analyzer import EMOTION_LEXICON

        data     = EMOTION_LEXICON.get(result.dominant, {})
        emoji    = data.get("emoji",  "😐")
        color    = data.get("color",  "#6b7280")

        self._emotion_icon.setText(emoji)
        self._emotion_label.setText(result.dominant.capitalize())
        self._emotion_label.setStyleSheet(
            f"color: {color}; font-size: 14px; font-weight: 700;"
        )
        self._emotion_tone.setText(result.overall_tone)

        # Clear old pills
        while self._emotion_pills.count():
            item = self._emotion_pills.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Add score pills for emotions with score > 0
        for emotion, pct in sorted(result.scores.items(),
                                   key=lambda x: x[1], reverse=True):
            if pct == 0:
                continue
            edata = EMOTION_LEXICON.get(emotion, {})
            ec    = edata.get("color", "#6b7280")
            eemj  = edata.get("emoji", "")
            pill  = QLabel(f"{eemj} {emotion.capitalize()}  {pct}%")
            pill.setStyleSheet(f"""
                background-color: {ec}18;
                color: {ec};
                border: 1px solid {ec}40;
                border-radius: 14px;
                padding: 4px 12px;
                font-size: 11px;
                font-weight: 600;
            """)
            self._emotion_pills.addWidget(pill)

    def on_transcript_update(self, text: str, is_rtl: bool = False):
        self._apply_text_direction(self._live_transcript, is_rtl)
        self._apply_text_direction(self._full_transcript, is_rtl)
        self._live_transcript.append(text)
        self._full_transcript.append(text)
        wc = len(self._live_transcript.toPlainText().split())
        self._wc_badge.setText(f"{wc} words")

    def on_language_detected(self, lang_name: str):
        """Show detected language in status bar."""
        self.on_status_change(f"Language: {lang_name}")
        # Update language combo to reflect detection
        idx = self._lang_combo.findText(lang_name)
        if idx >= 0:
            self._lang_combo.setCurrentIndex(idx)

    def _apply_text_direction(self, widget, is_rtl: bool):
        """Set RTL or LTR text direction on a QTextEdit."""
        if is_rtl:
            widget.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            widget.setStyleSheet(widget.styleSheet() +
                "\nQTextEdit { font-family: 'Noto Nastaliq Urdu', "
                "'Jameel Noori Nastaleeq', 'Arial Unicode MS', sans-serif; "
                "font-size: 15px; line-height: 2.0; }")
        else:
            widget.setLayoutDirection(Qt.LayoutDirection.LeftToRight)

    def on_status_change(self, message: str):
        self.statusMessage = message
        self._status_label.setText(message)

    def on_summary_ready(self, summary: str, action_items: list):
        self._pulse_timer.stop()
        self._summary_text.setPlainText(summary)
        self._action_list.clear()
        for item in action_items:
            self._action_list.addItem(f"  →  {item}")
        self._set_chip("chip_done", "✓ Complete")
        self._current_meeting_id = self.controller._current_meeting_id
        self._show_summary_tab()

    def on_error(self, message: str):
        self._pulse_timer.stop()
        self._set_chip("chip_err", "✕ Error")
        QMessageBox.critical(self, "Error", message)

    def closeEvent(self, event):
        """Clean up background threads on close."""
        if self._vc_listener:
            self._vc_listener.stop()
        if hasattr(self, 'controller') and self.controller._worker:
            self.controller._worker.quit()
        event.accept()
        """
Run this once to generate the app icon:
    python generate_icon.py
Creates: assets/icon.ico and assets/icon.png
"""

import os
from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)


def generate_icon():
    sizes = [256, 128, 64, 48, 32, 16]
    images = []

    for size in sizes:
        img  = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Background rounded rect
        pad = max(1, size // 16)
        r   = size // 5
        bg_color = (13, 26, 46, 255)       # #0d1a2e
        draw.rounded_rectangle(
            [pad, pad, size - pad, size - pad],
            radius=r, fill=bg_color
        )

        # Accent bar at top
        bar_h = max(2, size // 12)
        draw.rounded_rectangle(
            [pad, pad, size - pad, pad + bar_h],
            radius=r, fill=(79, 126, 247, 255)   # #4f7ef7
        )

        # "SN" text centered
        font_size = max(8, size // 3)
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except Exception:
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
            except Exception:
                font = ImageFont.load_default()

        text = "SN"
        bbox = draw.textbbox((0, 0), text, font=font)
        tw   = bbox[2] - bbox[0]
        th   = bbox[3] - bbox[1]
        tx   = (size - tw) // 2
        ty   = (size - th) // 2 + max(2, size // 20)

        # Shadow
        draw.text((tx + 1, ty + 1), text, font=font,
                  fill=(0, 0, 0, 120))
        # Main text
        draw.text((tx, ty), text, font=font,
                  fill=(255, 255, 255, 255))

        # Mic dot indicator
        dot_r = max(2, size // 14)
        dot_x = size - pad - dot_r - max(1, size // 20)
        dot_y = size - pad - dot_r - max(1, size // 20)
        draw.ellipse(
            [dot_x - dot_r, dot_y - dot_r,
             dot_x + dot_r, dot_y + dot_r],
            fill=(52, 208, 88, 255)   # #34d058 green
        )

        images.append(img)

    # Save PNG (largest)
    png_path = os.path.join(ASSETS_DIR, "icon.png")
    images[0].save(png_path)
    print(f"Saved: {png_path}")

    # Save ICO (all sizes)
    ico_path = os.path.join(ASSETS_DIR, "icon.ico")
    images[0].save(
        ico_path,
        format="ICO",
        sizes=[(s, s) for s in sizes]
    )
    print(f"Saved: {ico_path}")
    return ico_path, png_path


if __name__ == "__main__":
    ico, png = generate_icon()
    print(f"\nIcon generated successfully!")
    print(f"ICO: {ico}")
    print(f"PNG: {png}")
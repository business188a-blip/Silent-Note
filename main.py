"""
SilentNote – Offline Minutes Generator
Entry point — run this to start the app.
"""

import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from ui.main_window import UserInterface


def load_icon() -> QIcon:
    """Load app icon, generate if missing."""
    ico_path = os.path.join(os.path.dirname(__file__), "assets", "icon.ico")
    png_path = os.path.join(os.path.dirname(__file__), "assets", "icon.png")

    if not os.path.exists(ico_path):
        try:
            from generate_icon import generate_icon
            generate_icon()
        except Exception:
            pass

    for path in [ico_path, png_path]:
        if os.path.exists(path):
            return QIcon(path)
    return QIcon()


def main():
    # High DPI support
    os.environ.setdefault("QT_AUTO_SCREEN_SCALE_FACTOR", "1")

    app = QApplication(sys.argv)
    app.setApplicationName("SilentNote")
    app.setApplicationDisplayName("SilentNote")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("GCUF")
    app.setOrganizationDomain("gcuf.edu.pk")

    # App icon
    icon = load_icon()
    app.setWindowIcon(icon)

    # Font smoothing
    from PyQt6.QtGui import QFont
    font = QFont("Segoe UI", 10)
    font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
    app.setFont(font)

    window = UserInterface()
    window.setWindowIcon(icon)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
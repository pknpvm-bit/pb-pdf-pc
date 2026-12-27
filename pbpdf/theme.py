"""Light / Dark / Sepia themes."""
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication

THEMES = ("light", "dark", "sepia")

_PAL = {
    "light": dict(window="#f3f3f3", base="#ffffff", text="#1b1b1b", button="#eaeaea",
                  hl="#0067c0", hltext="#ffffff", alt="#f9fafb", view="#e8e8e8", border="#e0e0e0"),
    "dark": dict(window="#25272b", base="#1e1f22", text="#e5e7eb", button="#33363b",
                 hl="#3b82f6", hltext="#ffffff", alt="#2a2c30", view="#17181a", border="#44474d"),
    "sepia": dict(window="#efe6d2", base="#f8f1e1", text="#3b2f1e", button="#e2d5b8",
                  hl="#b45309", hltext="#ffffff", alt="#f3ead6", view="#d8cdb4", border="#c9b995"),
}


def viewer_bg(theme: str) -> QColor:
    return QColor(_PAL.get(theme, _PAL["light"])["view"])


def apply_theme(app: QApplication, theme: str):
    t = _PAL.get(theme, _PAL["light"])
    app.setStyle("Fusion")
    p = QPalette()
    p.setColor(QPalette.Window, QColor(t["window"]))
    p.setColor(QPalette.WindowText, QColor(t["text"]))
    p.setColor(QPalette.Base, QColor(t["base"]))
    p.setColor(QPalette.AlternateBase, QColor(t["alt"]))
    p.setColor(QPalette.Text, QColor(t["text"]))
    p.setColor(QPalette.Button, QColor(t["button"]))
    p.setColor(QPalette.ButtonText, QColor(t["text"]))
    p.setColor(QPalette.ToolTipBase, QColor(t["base"]))
    p.setColor(QPalette.ToolTipText, QColor(t["text"]))
    p.setColor(QPalette.Highlight, QColor(t["hl"]))
    p.setColor(QPalette.HighlightedText, QColor(t["hltext"]))
    p.setColor(QPalette.PlaceholderText, QColor(t["text"]).lighter(160))
    p.setColor(QPalette.Disabled, QPalette.Text, QColor(t["text"]).lighter(190))
    p.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(t["text"]).lighter(190))
    app.setPalette(p)
    font = app.font()
    font.setFamilies(["Segoe UI Variable Text", "Segoe UI", "Nirmala UI", font.family()])
    app.setFont(font)
    app.setStyleSheet(f"""
        QToolBar {{ border: none; spacing: 4px; padding: 3px 6px; }}
        QMenuBar {{ background: {t['window']}; padding: 2px 4px; }}
        QMenuBar::item {{ padding: 5px 10px; border-radius: 6px; background: transparent; }}
        QMenuBar::item:selected {{ background: {t['button']}; }}
        QMenu {{ background: {t['base']}; border: 1px solid {t['border']}; border-radius: 8px; padding: 5px; }}
        QMenu::item {{ padding: 6px 26px; border-radius: 5px; }}
        QMenu::item:selected {{ background: {t['button']}; }}
        QMenu::separator {{ height: 1px; background: {t['border']}; margin: 4px 8px; }}
        QToolButton {{ padding: 5px; border-radius: 6px; border: 1px solid transparent; }}
        QToolButton:hover:!checked {{ background: {t['button']}; }}
        QToolButton:checked {{ background: {t['button']}; border-color: {t['hl']}; }}
        QPushButton {{ background: {t['base']}; border: 1px solid {t['border']}; border-radius: 6px;
                       padding: 6px 16px; }}
        QPushButton:hover {{ background: {t['alt']}; border-color: {t['hl']}; }}
        QPushButton:default {{ background: {t['hl']}; color: {t['hltext']}; border-color: {t['hl']}; }}
        QLineEdit {{ background: {t['base']}; border: 1px solid {t['border']};
                       border-radius: 6px; padding: 4px 8px; }}
        QLineEdit:focus {{ border-bottom: 2px solid {t['hl']}; }}
        QPlainTextEdit, QTextEdit, QListWidget, QTreeWidget, QTableWidget {{ background: {t['base']};
                       border: 1px solid {t['border']}; border-radius: 8px; }}
        QTabWidget::pane {{ background: {t['base']}; border: 1px solid {t['border']}; border-radius: 8px; }}
        QTabWidget QScrollArea, QTabWidget QScrollArea > QWidget > QWidget {{ background: {t['base']}; }}
        QTabBar::tab {{ padding: 6px 13px; margin: 0 1px; border: none; border-bottom: 3px solid transparent;
                        background: transparent; }}
        QTabBar::tab:hover {{ background: {t['button']}; border-radius: 6px; }}
        QTabBar::tab:selected {{ border-bottom: 3px solid {t['hl']}; font-weight: 600; }}
        QScrollBar:vertical {{ width: 12px; background: transparent; }}
        QScrollBar:horizontal {{ height: 8px; background: transparent; }}
        QScrollBar::handle {{ background: #a0a0a0; border-radius: 4px; min-height: 30px; min-width: 30px; margin: 1px; }}
        QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
        QDockWidget::title {{ padding: 6px; background: {t['window']}; }}
        QStatusBar {{ border-top: 1px solid {t['border']}; }}
        QListWidget::item:selected {{ background: {t['hl']}; color: {t['hltext']}; }}
        QToolTip {{ border: 1px solid {t['border']}; border-radius: 4px; padding: 4px; }}
    """)

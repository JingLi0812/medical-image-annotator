"""Modern dark theme for the application."""

from PyQt5.QtWidgets import QApplication


class DarkTheme:
    """Modern dark theme colors and styles."""
    
    # Color palette
    BG_PRIMARY = "#1E1E2E"
    BG_SECONDARY = "#2D2D44"
    BG_TERTIARY = "#3A3A52"
    
    ACCENT_PRIMARY = "#00D9FF"
    ACCENT_SECONDARY = "#FF6B6B"
    ACCENT_SUCCESS = "#51CF66"
    
    TEXT_PRIMARY = "#E8E8E8"
    TEXT_SECONDARY = "#A8A8A8"
    TEXT_DISABLED = "#686878"
    
    BORDER_COLOR = "#45454D"
    HOVER_COLOR = "#4A4A62"
    
    @staticmethod
    def apply_theme(app: QApplication):
        """Apply dark theme to application."""
        stylesheet = f"""
        QMainWindow {{
            background-color: {DarkTheme.BG_PRIMARY};
            color: {DarkTheme.TEXT_PRIMARY};
        }}
        QMenuBar {{
            background-color: {DarkTheme.BG_SECONDARY};
            color: {DarkTheme.TEXT_PRIMARY};
            border-bottom: 1px solid {DarkTheme.BORDER_COLOR};
        }}
        QMenuBar::item:selected {{
            background-color: {DarkTheme.HOVER_COLOR};
        }}
        QMenu {{
            background-color: {DarkTheme.BG_SECONDARY};
            color: {DarkTheme.TEXT_PRIMARY};
            border: 1px solid {DarkTheme.BORDER_COLOR};
        }}
        QMenu::item:selected {{
            background-color: {DarkTheme.ACCENT_PRIMARY};
            color: {DarkTheme.BG_PRIMARY};
        }}
        QToolBar {{
            background-color: {DarkTheme.BG_SECONDARY};
            border-bottom: 1px solid {DarkTheme.BORDER_COLOR};
            spacing: 5px;
        }}
        QToolBar::separator {{
            background-color: {DarkTheme.BORDER_COLOR};
            width: 2px;
            margin: 3px;
        }}
        QDockWidget {{
            background-color: {DarkTheme.BG_PRIMARY};
            color: {DarkTheme.TEXT_PRIMARY};
        }}
        QDockWidget::title {{
            background-color: {DarkTheme.BG_SECONDARY};
            padding: 3px;
            border-bottom: 1px solid {DarkTheme.BORDER_COLOR};
        }}
        QLabel {{
            color: {DarkTheme.TEXT_PRIMARY};
        }}
        QSpinBox, QDoubleSpinBox, QComboBox {{
            background-color: {DarkTheme.BG_TERTIARY};
            color: {DarkTheme.TEXT_PRIMARY};
            border: 1px solid {DarkTheme.BORDER_COLOR};
            border-radius: 3px;
            padding: 2px;
        }}
        QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{
            border: 1px solid {DarkTheme.ACCENT_PRIMARY};
        }}
        QPushButton {{
            background-color: {DarkTheme.ACCENT_PRIMARY};
            color: {DarkTheme.BG_PRIMARY};
            border: none;
            border-radius: 4px;
            padding: 5px 15px;
            font-weight: bold;
        }}
        QPushButton:hover {{
            background-color: #00E5FF;
        }}
        QPushButton:pressed {{
            background-color: #00A8CC;
        }}
        QScrollBar:vertical {{
            background-color: {DarkTheme.BG_SECONDARY};
            width: 12px;
            border: none;
        }}
        QScrollBar::handle:vertical {{
            background-color: {DarkTheme.BORDER_COLOR};
            border-radius: 6px;
            min-height: 20px;
        }}
        QScrollBar::handle:vertical:hover {{
            background-color: {DarkTheme.ACCENT_PRIMARY};
        }}
        QStatusBar {{
            background-color: {DarkTheme.BG_SECONDARY};
            color: {DarkTheme.TEXT_PRIMARY};
            border-top: 1px solid {DarkTheme.BORDER_COLOR};
        }}
        QSlider::groove:horizontal {{
            background-color: {DarkTheme.BG_TERTIARY};
            height: 8px;
            border-radius: 4px;
        }}
        QSlider::handle:horizontal {{
            background-color: {DarkTheme.ACCENT_PRIMARY};
            width: 18px;
            margin: -5px 0;
            border-radius: 9px;
        }}
        """
        app.setStyleSheet(stylesheet)

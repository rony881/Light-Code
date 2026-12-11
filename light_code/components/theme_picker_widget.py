import sys

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QApplication, QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea, QVBoxLayout, QWidget


THEMES = [
    "Light Code Dark",
    "Light Code Light",
    "Moon Night"
]

class ThemeCard(QFrame):
    clicked = pyqtSignal(str)

    def __init__(self, name) -> None:
        super().__init__()

        self.name = name
        self.selected = False

        self.setFixedHeight(78)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setup_ui()

    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(12)

        name_label = QLabel(self.name)
        name_label.setStyleSheet("""
            color: #d4d4d8;
            font-size: 13px;
            border: none;
        """)
        layout.addWidget(name_label)
        layout.addStretch()
        
        self.check = QLabel("✓")
        self.check.setStyleSheet(
          "color: #89b4fa; font-size: 16px; font-weight: bold;border: none;"
        )
        self.check.hide()
        layout.addWidget(self.check)
        
        self.update_style()

    def update_style(self):
        if self.selected:
            self.setStyleSheet("""
                QFrame {
                    background: #303642;
                    border: 1px solid #89b4fa;
                    border-radius: 8px;
                }
            """)
            self.check.show()
        else:
            self.setStyleSheet("""
                QFrame {
                    background: transparent;
                    border: 1px solid transparent;
                    border-radius: 8px;
                }
                QFrame:hover {
                    background: #292e39;
                    border: 1px solid #414857;
                }
            """)
            self.check.hide()

    def set_selected(self, selected: bool):
        self.selected = selected
        self.update_style()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.name)

        super().mousePressEvent(event)


class ThemePickerWidget(QWidget):
    theme_changed = pyqtSignal(str)

    def __init__(self, parent=None, current_theme="Light Code Dark"):
        super().__init__(parent)

        self.current_theme = current_theme
        self.themes = {}

        self.setMinimumSize(380, 450)

        self.build_ui()

    def build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(18, 18, 18, 18)
        main_layout.setSpacing(12)
        

        self.setStyleSheet("""
            ThemeSelector {
                background: #191d25;
            }
        """)

        
        title = QLabel("Themes")
        title.setStyleSheet(
            "font-size: 20px; font-weight: 600; color: #e4e4e7;"
        )

        subtitle = QLabel("Choose a theme for your editor.")
        subtitle.setStyleSheet("color: #9299a5; font-size: 12px;")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search themes...")
        self.search.setClearButtonEnabled(True)

        self.search.setStyleSheet("""
            QLineEdit {
                background: #20242d;
                color: #e4e4e7;
                border: 1px solid #383e49;
                border-radius: 7px;
                padding: 9px;
            }
            QLineEdit:focus {
                border: 1px solid #89b4fa;
            }
        """)

        self.search.textChanged.connect(self.filter_themes)
        main_layout.addWidget(self.search)
        
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)

        self.container = QWidget()
        self.theme_layout = QVBoxLayout(self.container)
        self.theme_layout.setContentsMargins(0, 0, 4, 0)
        self.theme_layout.setSpacing(5)

        self.scroll_area.setWidget(self.container)
        main_layout.addWidget(self.scroll_area, 1)
        
        footer = QHBoxLayout()

        self.selected_label = QLabel(f"Selected: {self.current_theme}")
        self.selected_label.setStyleSheet("color: #9299a5; font-size: 11px;")

        self.apply_btn = QPushButton("Apply Theme")
        self.apply_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        self.apply_btn.setStyleSheet("""
            QPushButton {
                background: #89b4fa;
                color: #171923;
                border: none;
                border-radius: 6px;
                padding: 9px 15px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #a5c8ff;
            }
        """)

        self.apply_btn.clicked.connect(self.apply_theme)

        footer.addWidget(self.selected_label)
        footer.addStretch()
        footer.addWidget(self.apply_btn)

        main_layout.addLayout(footer)
        self.populate_themes()

    def populate_themes(self):
        for name in THEMES:
            card = ThemeCard(name)
            card.clicked.connect(self.select_theme)

            self.themes[name] = card
            self.theme_layout.addWidget(card)

        self.theme_layout.addStretch()
        self.select_theme(self.current_theme)
        
    def select_theme(self, name):
        self.current_theme = name
        for theme_name, card in self.themes.items():
            card.set_selected(theme_name == name)
        self.selected_label.setText(f"Selected: {name}")

    def apply_theme(self):
        self.theme_changed.emit(
            self.current_theme,
        )

    def filter_themes(self):
        query = self.search.text().strip().lower()
        for name, card in self.themes.items():
            card.setVisible(query in name.lower())

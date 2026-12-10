from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel


class ThemeCard(QFrame):
    clicked = pyqtSignal(str)

    def __init__(self, name) -> None:
        super().__init__()

        self.name = name
        self.selected = False

        self.setFixedHeight(78)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(12)

        name_label = QLabel(self.name)
        name_label.setStyleSheet("""
            color: #d4d4d8;
            font-size: 13px;
        """)
        layout.addWidget(name_label)
        layout.addStretch()
        
        self.check = QLabel("✓")
        self.check.setStyleSheet(
                    "color: #89b4fa; font-size: 16px; font-weight: bold;"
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

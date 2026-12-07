
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFontComboBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox
)

from light_code.base_widgets.base_widget import BaseWidget
from light_code.settings import settings
from light_code.utils.logger import logger

header_stylesheet = """
QLabel{
    color: #e1e1e1;
    background: transparent;
    font-size: 20px;
  }
"""

subheader_stylesheet = """
QLabel{
    color: #b8b8b8;
    font-size: 14px;
}
"""

STYLESHEET = """
    background: #0A0E14;
"""

EDITABLE_KEYS = [
    "window_font_family", "window_font_size",
    "editor_font_family", "editor_font_size",
]

def make_header(text: str):
    header = QLabel(text=text)
    header.setStyleSheet(header_stylesheet)
    return header

def make_subheader(text: str):
    sub_header =make_header(text=text)
    sub_header.setStyleSheet(subheader_stylesheet)
    return sub_header

class SettingsWidget(BaseWidget):
    settings_changed = pyqtSignal(str) 
    window_font_changed = pyqtSignal(str)
    
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowFlag(Qt.WindowType.Window)
        self.setWindowTitle("Light Code Settings")
        self.resize(420, 500)
        self.setStyleSheet(STYLESHEET)
        
        self.setup_ui()
        self.connect_changes()
        self.update_display()
    
    def setup_ui(self):    
        self.main_layout.setContentsMargins(10,15,15,15)
        self.main_layout.setSpacing(16)

        # Buttons
        button_layout = QHBoxLayout()
        
        self.reset_button = QPushButton("Reset")
        self.reset_button.clicked.connect(self.reset_settings)
        self.save_button = QPushButton("Save")
        self.save_button.clicked.connect(self.save)

        button_layout.addWidget(make_header("Settings"))
        button_layout.addStretch()
        button_layout.addWidget(self.reset_button)
        button_layout.addWidget(self.save_button)

        self.add(button_layout)
        
        # Window Settings
        self.window_settings = WindowSettingsWidget(self)
        self.add(self.window_settings)

        # Editor settings
        self.editor_settings = EditorSettingsWidget(self)
        self.add(self.editor_settings)
       
        self.main_layout.addStretch()
        
    def connect_changes(self):
        w = self.window_settings
        e = self.editor_settings
        w.window_font_family.currentFontChanged.connect(
            lambda f: settings.set("window_font_family", f.family())
        )
        w.window_font_size.valueChanged.connect(
            lambda v: settings.set("window_font_size", v))
        e.editor_font_family.currentFontChanged.connect(
            lambda f: settings.set("editor_font_family", f.family()))
        e.editor_font_size.valueChanged.connect(
            lambda v: settings.set("editor_font_size", v))
        w.window_font_size.setKeyboardTracking(False)
        e.editor_font_size.setKeyboardTracking(False)

    def reset_settings(self):
        settings.reset()
        self.update_display()

    def update_display(self):
        w, e = self.window_settings, self.editor_settings
        widgets = [
            w.window_font_family,
            w.window_font_size,
            e.editor_font_family,
            e.editor_font_size
        ]
        for widget in widgets:
            widget.blockSignals(True)
        w.window_font_family.setCurrentFont(QFont(settings.get("window_font_family")))
        w.window_font_size.setValue(settings.get("window_font_size"))
        e.editor_font_family.setCurrentFont(QFont(settings.get("editor_font_family")))
        e.editor_font_size.setValue(settings.get("editor_font_size"))
        for widget in widgets:
            widget.blockSignals(False)       

    def save(self):
        settings.set("window_font_family", self.window_settings.window_font_family.currentFont().family())
        settings.set("window_font_size", self.window_settings.window_font_size.value())
        settings.set("editor_font_family", self.editor_settings.editor_font_family.currentFont().family())
        settings.set("editor_font_size", self.editor_settings.editor_font_size.value())
        logger.info("Settings Saved")


class WindowSettingsWidget(BaseWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.main_layout.setContentsMargins(15, 5, 5, 5)
        self.main_layout.setSpacing(10)
        
        self.add(make_header("Window Settings"))
        self.main_layout.addStretch()
        
        self.add(make_subheader("Window Font Family:"))
        self.window_font_family = QFontComboBox(self)
        self.add(self.window_font_family)

        self.add(make_subheader("Window Font Size:"))
        self.window_font_size = QSpinBox(self)
        self.window_font_size.setRange(8, 50)
        self.window_font_size.setSuffix(" px")
        self.add(self.window_font_size)
 

class EditorSettingsWidget(BaseWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.main_layout.setContentsMargins(15, 5, 5, 5)
        self.main_layout.setSpacing(10)

        self.add(make_header("Editor Settings"))
        self.main_layout.addStretch()
 
        self.add(make_subheader("Editor Font Family:"))
        self.editor_font_family = QFontComboBox(self)
        self.add(self.editor_font_family)

        self.add(make_subheader("Editor Font Size:"))
        self.editor_font_size = QSpinBox(self)
        self.editor_font_size.setRange(8, 50)
        self.add(self.editor_font_size)
        
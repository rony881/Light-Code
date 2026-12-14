
from PyQt6.QtCore import QSettings, Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFontComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget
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


class SettingRow(QWidget):
    def __init__(self, parent, title: str, description: str = "") -> None:
        super().__init__(parent)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 12, 0, 12)
        layout.setSpacing(20)
        
        text_layout = QVBoxLayout()
        text_layout.setSpacing(4)
        
        title_label = QLabel(title)
        title_label.setStyleSheet("""
            color: #e4e4e7;
            font-size: 13px;
            font-weight: 500;
        """)

        text_layout.addWidget(title_label)

        if description:
            description_label = QLabel(description)
            description_label.setWordWrap(True)
            description_label.setStyleSheet("""
                color: #9299a5;
                font-size: 11px;
            """)
            text_layout.addWidget(description_label)

        layout.addLayout(text_layout, 1)

        self.control_layout = QHBoxLayout()
        layout.addLayout(self.control_layout)

    def add_control(self, widget):
        self.control_layout.addWidget(widget)

class SettingsPage(QWidget):
    def __init__(self, title, description: str = "" ) -> None:
        super().__init__()
        
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(25, 22, 25, 22)
        self.main_layout.setSpacing(10)
        
        heading = QLabel(title)
        heading.setStyleSheet("""
            color: #e4e4e7;
            font-size: 21px;
            font-weight: 600;
        """)

        self.main_layout.addWidget(heading)

        if description:
            subtitle = QLabel(description)
            subtitle.setStyleSheet("""
                color: #9299a5;
                font-size: 12px;
            """)
            self.main_layout.addWidget(subtitle)
            
        self.main_layout.addSpacing(15)

    def add_setting(self, row):
        self.main_layout.addWidget(row)

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background: #303641; max-height: 1px;")

        self.main_layout.addWidget(separator)

class NewSettingsWidget(QWidget):
    
    setting_changed = pyqtSignal(str, object)

    def __init__(self, parent) -> None:
        super().__init__(parent)

        self.settings = QSettings(
            organization= "Rony",
            application= "Light Code"
        )
        self.pages = {}
        self.navigations_buttons = {}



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

        button_layout.addWidget(make_header("Settings"))
        button_layout.addStretch()
        button_layout.addWidget(self.reset_button)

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
        settings.reset(EDITABLE_KEYS)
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
        
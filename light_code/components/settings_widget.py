
from PyQt6.QtCore import QSettings, Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFontComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget
)

from light_code.base_widgets.base_widget import BaseWidget
from light_code.settings import settings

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

DEFAULT_SETTINGS = {
    "general/auto_save": False,
    "general/restore_session": True,

    "editor/font_family": "JetBrains Mono",
    "editor/font_size": 13,
    "editor/tab_size": 4,
    "editor/word_wrap": False,
    "editor/line_numbers": True,
    "editor/auto_indent": True,
    "editor/minimap": False,

    "appearance/theme": "Ayu Dark",
    "appearance/ui_scale": 100,
}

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

class SettingsWidget(QWidget):
    
    setting_changed = pyqtSignal(str, object)

    def __init__(self, parent) -> None:
        super().__init__(parent)

        self.settings = QSettings(
            organization= "Rony",
            application= "Light Code"
        )
        self.pages = {}
        self.navigation_buttons = {}
        
        self.setup_ui()
        self.load_settings()

    def setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setFixedWidth(200)
        sidebar.setStyleSheet("""
            QFrame {
                background: #191d25;
                border-right: 1px solid #303641;
            }
        """)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(12, 20, 12, 15)
        sidebar_layout.setSpacing(5)

        title = QLabel("Settings")
        title.setStyleSheet("""
            color: #e4e4e7;
            font-size: 19px;
            font-weight: 600;
            padding: 0 8px 12px 8px;
        """)
        
        sidebar_layout.addWidget(title)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search settings...")
        self.search.setClearButtonEnabled(True)
        self.search.setStyleSheet("""
            QLineEdit {
                background: #20242d;
                color: #e4e4e7;
                border: 1px solid #383e49;
                border-radius: 6px;
                padding: 8px;
                font-size: 11px;
            }
            QLineEdit:focus {
                border-color: #89b4fa;
            }
        """)
        self.search.textChanged.connect(self.search_settings)

        sidebar_layout.addWidget(self.search)
        sidebar_layout.addSpacing(12)

        navigation_items = [
            ("General", "⚙"),
            ("Editor", "▤"),
            ("Appearance", "◐"),
        ]

        for name, icon in navigation_items:

            button = QPushButton(f"{icon}   {name}")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setCheckable(True)

            button.setStyleSheet("""
                QPushButton {
                    text-align: left;
                    color: #aeb5c2;
                    background: transparent;
                    border: none;
                    border-radius: 6px;
                    padding: 10px;
                    font-size: 12px;
                }

                QPushButton:hover {
                    background: #252b35;
                }

                QPushButton:checked {
                    background: #303642;
                    color: #89b4fa;
                }
            """)

            button.clicked.connect(
                lambda checked, n=name: self.show_page(n)
            )

            sidebar_layout.addWidget(button)
            self.navigation_buttons[name] = button

        sidebar_layout.addStretch()

        reset_button = QPushButton("↺   Reset to defaults")
        reset_button.setCursor(Qt.CursorShape.PointingHandCursor)

        reset_button.setStyleSheet("""
            QPushButton {
                color: #9299a5;
                background: transparent;
                border: none;
                padding: 9px;
                text-align: left;
                font-size: 11px;
            }
            QPushButton:hover {
                color: #f38ba8;
                background: #252b35;
                border-radius: 6px;
            }
        """)

        reset_button.clicked.connect(self.reset_settings)

        sidebar_layout.addWidget(reset_button)

        main_layout.addWidget(sidebar)

        # Content area
        self.stack = QStackedWidget()

        self.stack.setStyleSheet("""
            QStackedWidget {
                background: #1f232c;
            }
        """)

        self.create_pages()

        main_layout.addWidget(self.stack, 1)

        self.show_page("General")

        self.setStyleSheet("""
            SettingsWidget {
                background: #1f232c;
            }
        """)
        
    def create_pages(self):
        self.pages["General"] = self.create_general_page()
        self.pages["Editor"] = self.create_editor_page()
        self.pages["Appearance"] = self.create_appearance_page()

        for page in self.pages.values():

            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.Shape.NoFrame)

            scroll.setWidget(page)

            self.stack.addWidget(scroll)

    def create_general_page(self):
        page = SettingsPage(
            "General",
            "Configure general application preferences."
        )

        self.auto_save = QCheckBox()
        self.auto_save.stateChanged.connect(
            lambda value: self.save_setting(
                "general/auto_save", bool(value)
            )
        )

        row = SettingRow(
            "Auto Save",
            "Automatically save files when changes are made."
        )
        row.add_control(self.auto_save)
        page.add_setting(row)

        self.restore_session = QCheckBox()
        self.restore_session.stateChanged.connect(
            lambda value: self.save_setting(
                "general/restore_session", bool(value)
            )
        )

        row = SettingRow(
            "Restore Session",
            "Restore previously opened files when launching."
        )
        row.add_control(self.restore_session)
        page.add_setting(row)

        page.main_layout.addStretch()

        return page

    def create_editor_page(self):
        page = SettingsPage(
            "Editor",
            "Customize your coding environment."
        )

        # Font family

        self.font_family = QComboBox()
        self.font_family.setEditable(True)

        self.font_family.addItems([
            "JetBrains Mono",
            "Fira Code",
            "Cascadia Code",
            "Ubuntu Mono",
            "Monospace",
        ])

        self.font_family.setFixedWidth(155)

        self.font_family.currentTextChanged.connect(
            lambda value: self.save_setting(
                "editor/font_family", value
            )
        )

        row = SettingRow(
            "Font Family",
            "Choose the editor's font family."
        )
        row.add_control(self.font_family)
        page.add_setting(row)

        # Font size

        self.font_size = QSpinBox()
        self.font_size.setRange(8, 40)
        self.font_size.setFixedWidth(80)

        self.font_size.valueChanged.connect(
            lambda value: self.save_setting(
                "editor/font_size", value
            )
        )

        row = SettingRow(
            "Font Size",
            "Adjust the editor text size."
        )
        row.add_control(self.font_size)
        page.add_setting(row)

        # Tab size

        self.tab_size = QSpinBox()
        self.tab_size.setRange(1, 16)
        self.tab_size.setFixedWidth(80)

        self.tab_size.valueChanged.connect(
            lambda value: self.save_setting(
                "editor/tab_size", value
            )
        )

        row = SettingRow(
            "Tab Size",
            "Number of spaces used for indentation."
        )
        row.add_control(self.tab_size)
        page.add_setting(row)

        # Checkboxes

        editor_options = [
            ("Word Wrap", "editor/word_wrap",
             "Wrap long lines automatically."),

            ("Line Numbers", "editor/line_numbers",
             "Show line numbers in the editor."),

            ("Auto Indent", "editor/auto_indent",
             "Automatically indent new lines."),

            ("Minimap", "editor/minimap",
             "Show a code overview beside the editor."),
        ]

        self.editor_checks = {}

        for name, key, description in editor_options:

            checkbox = QCheckBox()

            checkbox.stateChanged.connect(
                lambda value, k=key: self.save_setting(
                    k, bool(value)
                )
            )

            self.editor_checks[key] = checkbox

            row = SettingRow(name, description)
            row.add_control(checkbox)

            page.add_setting(row)

        page.main_layout.addStretch()

        return page

    def create_appearance_page(self):
        page = SettingsPage(
            "Appearance",
            "Personalize the appearance of Light Code."
        )

        self.theme_combo = QComboBox()

        self.theme_combo.addItems([
            "Ayu Dark",
            "Ayu Mirage",
            "One Dark",
            "Dracula",
            "Nord",
            "GitHub Dark",
            "Tokyo Night",
            "Catppuccin Mocha",
            "Gruvbox Dark",
            "Ayu Light",
            "GitHub Light",
            "Catppuccin Latte",
        ])

        self.theme_combo.setFixedWidth(165)

        self.theme_combo.currentTextChanged.connect(
            lambda value: self.save_setting(
                "appearance/theme", value
            )
        )

        row = SettingRow(
            "Color Theme",
            "Select your preferred editor theme."
        )

        row.add_control(self.theme_combo)
        page.add_setting(row)

        # UI Scale

        self.ui_scale = QSpinBox()
        self.ui_scale.setRange(75, 150)
        self.ui_scale.setSuffix("%")
        self.ui_scale.setFixedWidth(80)

        self.ui_scale.valueChanged.connect(
            lambda value: self.save_setting(
                "appearance/ui_scale", value
            )
        )

        row = SettingRow(
            "UI Scale",
            "Adjust the application interface size."
        )

        row.add_control(self.ui_scale)
        page.add_setting(row)

        page.main_layout.addStretch()

        return page

    def show_page(self, name):

        page_names = list(self.pages.keys())
        index = page_names.index(name)

        self.stack.setCurrentIndex(index)

        for page_name, button in self.navigation_buttons.items():
            button.setChecked(page_name == name)
        
    def search_settings(self, text):

        if not text.strip():
            return

        text = text.lower()

        for name, page in self.pages.items():

            if text in name.lower():
                self.show_page(name)
                return

            for label in page.findChildren(QLabel):

                if text in label.text().lower():
                    self.show_page(name)
                    return

    def load_settings(self):

        self.auto_save.setChecked(
            self.settings.value(
                "general/auto_save",
                DEFAULT_SETTINGS["general/auto_save"],
                type=bool
            )
        )

        self.restore_session.setChecked(
            self.settings.value(
                "general/restore_session",
                DEFAULT_SETTINGS["general/restore_session"],
                type=bool
            )
        )

        self.font_family.setCurrentText(
            self.settings.value(
                "editor/font_family",
                DEFAULT_SETTINGS["editor/font_family"]
            )
        )

        self.font_size.setValue(
            self.settings.value(
                "editor/font_size",
                DEFAULT_SETTINGS["editor/font_size"],
                type=int
            )
        )

        self.tab_size.setValue(
            self.settings.value(
                "editor/tab_size",
                DEFAULT_SETTINGS["editor/tab_size"],
                type=int
            )
        )

        for key, checkbox in self.editor_checks.items():

            checkbox.setChecked(
                self.settings.value(
                    key,
                    DEFAULT_SETTINGS[key],
                    type=bool
                )
            )

        self.theme_combo.setCurrentText(
            self.settings.value(
                "appearance/theme",
                DEFAULT_SETTINGS["appearance/theme"]
            )
        )

        self.ui_scale.setValue(
            self.settings.value(
                "appearance/ui_scale",
                DEFAULT_SETTINGS["appearance/ui_scale"],
                type=int
            )
        )
        
    def reset_settings(self):

        answer = QMessageBox.question(
            self,
            "Reset Settings",
            "Are you sure you want to restore default settings?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        self.settings.clear()

        for key, value in DEFAULT_SETTINGS.items():
            self.settings.setValue(key, value)

        self.load_settings()

        for key, value in DEFAULT_SETTINGS.items():
            self.setting_changed.emit(key, value)

    def save_setting(self, key, value):
        self.settings.setValue(key, value)
        self.setting_changed.emit(key, value)


# class SettingsWidget(BaseWidget):
#     settings_changed = pyqtSignal(str) 
#     window_font_changed = pyqtSignal(str)
    
#     def __init__(self, parent=None) -> None:
#         super().__init__(parent)
#         self.setWindowFlag(Qt.WindowType.Window)
#         self.setWindowTitle("Light Code Settings")
#         self.resize(420, 500)
#         self.setStyleSheet(STYLESHEET)
        
#         self.setup_ui()
#         self.connect_changes()
#         self.update_display()
    
#     def setup_ui(self):    
#         self.main_layout.setContentsMargins(10,15,15,15)
#         self.main_layout.setSpacing(16)

#         # Buttons
#         button_layout = QHBoxLayout()
        
#         self.reset_button = QPushButton("Reset")
#         self.reset_button.clicked.connect(self.reset_settings)

#         button_layout.addWidget(make_header("Settings"))
#         button_layout.addStretch()
#         button_layout.addWidget(self.reset_button)

#         self.add(button_layout)
        
#         # Window Settings
#         self.window_settings = WindowSettingsWidget(self)
#         self.add(self.window_settings)

#         # Editor settings
#         self.editor_settings = EditorSettingsWidget(self)
#         self.add(self.editor_settings)
       
#         self.main_layout.addStretch()
        
#     def connect_changes(self):
#         w = self.window_settings
#         e = self.editor_settings
#         w.window_font_family.currentFontChanged.connect(
#             lambda f: settings.set("window_font_family", f.family())
#         )
#         w.window_font_size.valueChanged.connect(
#             lambda v: settings.set("window_font_size", v))
#         e.editor_font_family.currentFontChanged.connect(
#             lambda f: settings.set("editor_font_family", f.family()))
#         e.editor_font_size.valueChanged.connect(
#             lambda v: settings.set("editor_font_size", v))
#         w.window_font_size.setKeyboardTracking(False)
#         e.editor_font_size.setKeyboardTracking(False)

#     def reset_settings(self):
#         settings.reset(EDITABLE_KEYS)
#         self.update_display()

#     def update_display(self):
#         w, e = self.window_settings, self.editor_settings
#         widgets = [
#             w.window_font_family,
#             w.window_font_size,
#             e.editor_font_family,
#             e.editor_font_size
#         ]
#         for widget in widgets:
#             widget.blockSignals(True)
#         w.window_font_family.setCurrentFont(QFont(settings.get("window_font_family")))
#         w.window_font_size.setValue(settings.get("window_font_size"))
#         e.editor_font_family.setCurrentFont(QFont(settings.get("editor_font_family")))
#         e.editor_font_size.setValue(settings.get("editor_font_size"))
#         for widget in widgets:
#             widget.blockSignals(False)       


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
        
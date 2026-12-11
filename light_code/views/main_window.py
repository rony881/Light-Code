# src/light_code/views/main_window.py

from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QMainWindow,
    QMessageBox,
    QSplitter,
)

from light_code.components.settings_widget import SettingsWidget
from light_code.components.theme_picker_widget import ThemePickerWidget
from light_code.config import STYLE_SHEET_FILE, WINDOW_LOGO
from light_code.editor.editor import BaseEditor
from light_code.services.file_service import UnsupportedFileError, read_file, rename_file, write_file
from light_code.base_widgets.base_widget import BaseWidget
from light_code.components.top_bar import TopBar
from light_code.components.statusbar import StatusBar
from light_code.dialogs.file_dialogs import ask_file_name, ask_number
from light_code.components.find_replace_bar import FindReplaceBar
from light_code.settings import settings
from light_code.views.editor_area import EditorArea
from light_code.views.left_dock import LeftDock
from light_code.views.right_dock import RightDock
from light_code.utils.logger import logger



class MainWindow(QMainWindow):
    """
    Main application window containing MenuBar, Editor,
    Left Panel, Right Panel, Down Panel etc.
    """

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        logger.info("Initializing MainWindow")
        self.setWindowTitle("Light Code")
        self.setWindowIcon(QIcon(WINDOW_LOGO))
        self.resize(
            settings.get("window_width"),
            settings.get("window_height")
        )
        self.apply_window_stylesheet()
        settings.setting_changed.connect(self._on_setting_changed)
        self.settings_widget = None
        self.themes_picker = None

        # ============= Central Widget ============
        self.central_widget = BaseWidget()
        self.setCentralWidget(self.central_widget)

        # ============= Top Bar (menu bar + buttons) ===============
        self.top_bar = TopBar(parent=self)
        self.menu_bar = self.top_bar.menu_bar
        self.central_widget.add(self.top_bar)

        # ============= Find and Replace Bar ======
        self.find_replace_bar = FindReplaceBar(self)
        self.central_widget.add(self.find_replace_bar)
        
        # ==================== Splitter =======================
        # This splitter container widget would contain 3 panels-
        # left,right and the contral panel.
        self.splitter_container = QSplitter(Qt.Orientation.Horizontal)
        self.splitter_container.setObjectName("splitter")
        self.central_widget.add(self.splitter_container)

        self.LEFT_PANEL_INDEX = 0
        self.RIGHT_PANEL_INDEX = -1

        # ============= Left Panel ================
        self.left_panel = LeftDock(parent=self)
        self.splitter_container.addWidget(self.left_panel)
        self.left_panel.explorer_file_selected_conn(self.open_path)
        self.left_panel.file_explorer.set_new_file_btn_conn(self.new_file)

        # ============= Central Panel ==============
        self.central_panel = EditorArea(parent=self)
        self.central_panel.currentChanged.connect(
            lambda _: self.find_replace_bar.set_editor(self.central_panel.currentWidget())
        )
        self.splitter_container.addWidget(self.central_panel)

        # ============= Right Panel ==============
        self.right_panel = RightDock(parent=self)
        self.right_panel.output_panel.minimize_btn.clicked.connect(self.toggle_right_panel)
        self.splitter_container.addWidget(self.right_panel)
        
        if settings.get("splitter_state"):
            self.splitter_container.restoreState(settings.get("splitter_state"))
        else:
            self.splitter_container.setSizes([260, 1000, 0])

        # ==================== Status Bar ======================
        self.status_bar = StatusBar(self)
        self.setStatusBar(self.status_bar)

        self.status_bar.setLeftPanelToggleBtnConn(self.toggle_left_panel)
        self.status_bar.setRightPanelToggleBtnConn(self.toggle_right_panel)
        self.status_bar.setGitBtnConn(self.show_git_panel)
        self.status_bar.setExplorerBtnConn(self.show_explorer_panel)
        self.status_bar.setAgentBtnConn(self.show_agent_panel)
        self.status_bar.setOutputBtnConn(self.show_output_panel)
        self.central_panel.cursor_moved.connect(self.status_bar.set_cursor_position)
        self.central_panel.language_changed.connect(self.status_bar.set_language)
        
    def _on_setting_changed(self, key, value):
        if key in ("window_font_family", "window_font_size"):
            self.apply_window_stylesheet()

    def apply_window_stylesheet(self):
        font = QFont(settings.get("window_font_family"))
        font.setPixelSize(settings.get("window_font_size"))
        QApplication.setFont(font)
        self.setStyleSheet(self.read_style_sheet())

    def open_path(self, file_path: str) -> None:
        logger.info(f"Opening file from explorer: {file_path}")
        if not file_path:
            return
            
        path = Path(file_path)
        
        try:
            file = read_file(path)
        except UnsupportedFileError as e:
            reason = f"Can't Open File {path.name}\n\n{e}"
        except UnicodeDecodeError:
            reason = "The file is not valid UTF-8 text."
        except OSError as e:
            reason = e.strerror or str(e)
        else:
            self.central_panel.add_tab(
                tab_name = path.name,
                file_path = str(path),
                content = file.text 
            )
            return
    
        QMessageBox.warning(
            self, "Open File Failed", f"Reason: {reason}"
        )

    def _left_panel_width(self) -> int:
        return self.splitter_container.sizes()[0]

    def set_left_panel_visible(self, visible: bool):
        sizes = self.splitter_container.sizes()

        if visible:
            sizes[self.LEFT_PANEL_INDEX] = 260
        else:
            sizes[self.LEFT_PANEL_INDEX] = 0
        self.splitter_container.setSizes(sizes)

    def _right_panel_width(self):
        return self.splitter_container.sizes()[self.RIGHT_PANEL_INDEX]

    def set_right_panel_visible(self, visible: bool):
        sizes = self.splitter_container.sizes()

        if visible:
            sizes[self.RIGHT_PANEL_INDEX] = 260
        else:
            sizes[self.RIGHT_PANEL_INDEX] = 0
        self.splitter_container.setSizes(sizes)

    def _show_left_panel(self, name: str):
        logger.info(f"Opening {name} panel")
        self.left_panel.show_panel(name)
        if self._left_panel_width() < 5:
            self.set_left_panel_visible(True)

    def _show_right_panel(self, name: str):
        logger.info(f"Opening {name} panel")
        self.right_panel.show_panel(name)
        if self._right_panel_width() < 5:
            self.set_right_panel_visible(True)

    def read_style_sheet(self, styleSheetFile: str = STYLE_SHEET_FILE) -> str:
        qss = read_file(styleSheetFile).text
        s = settings.get("window_font_size")
        tokens = {"@FS_SM@": s - 1, "@FS@": s, "@FS_MD@": s + 1, "@FS_LG@": s + 2}
        for token, px in tokens.items():
            qss = qss.replace(token, str(px))
        return qss
    
    # File / Edit / View / Settings / About / Help methods unchanged below...

    # ─────────────────────────────────────────────
    # File
    # ─────────────────────────────────────────────

    def new_file(self):
        """Create a new file."""
        logger.info("Creating new file")

        file_name = ask_file_name(self, "New File", "File Name:")
        if not file_name:
            return

        file_path = self.left_panel.file_explorer.new_file(file_name)
        if file_path is None:
            QMessageBox.warning(
                self, "New File", f'A file named "{file_name}" already exists.'
            )
            return

        self.open_path(str(file_path))

    def open_file(self):
        """Ask the user to select a file and open it."""
        logger.info("Opening file...")
        file_path = QFileDialog.getOpenFileName(self, "Open File", "", "All Files (*)")[
            0
        ]
        self.open_path(file_path=file_path)

    def browse_folder(self):
        """Open a folder."""
        self.left_panel.file_explorer.browse_folder()

    def save_file(self):
        """Save the current file."""
        editor = self.central_panel.current_editor()

        if editor is None or not editor.file_path:
            logger.warning("No file selected to save")
            return
            
        try:
            write_file(editor.file_path, editor.text())
        except OSError as e:
            QMessageBox.critical(
                self, "Save Failed", f"{editor.file_path}\n\n{e.strerror or e}"
            )
            return
        editor.setModified(False)
        self.status_bar.set_status_message(f"Saved {Path(editor.file_path).name}")
        
    def rename_file(self):
        editor = self.central_panel.current_editor()
        if editor is None or not editor.file_path:
            return
    
        old_path = editor.file_path
        new_name = ask_file_name(self, "Rename File", "New file name:", Path(old_path).name)
        if not new_name:
            return
        try:
            new_path = rename_file(old_path, new_name)
        except OSError as e:
            QMessageBox.warning(self, "Rename Failed", str(e))
            return
        self.central_panel.rename_tab(old_path, str(new_path))

    def close_tab(self):
        """Close the current editor tab."""
        index = self.central_panel.currentIndex()
        if index != -1:
            self.central_panel.on_close_tab(index)

    def closeEvent(self, event):
        if not self.central_panel.confirm_close_all():
            event.ignore()
            return
        self.right_panel.output_panel.code_runner.stop()
        settings.set("window_width", self.width())
        settings.set("window_height", self.height())
        settings.set("splitter_state", self.splitter_container.saveState())
        event.accept()

    # ─────────────────────────────────────────────
    # Edit
    # ─────────────────────────────────────────────

    def undo(self):
        """Undo the last editing operation."""
        self.central_panel.undo()

    def redo(self):
        """Redo the last editing operation."""
        self.central_panel.redo()

    def cut(self):
        """Cut the selected text."""
        self.central_panel.cut()

    def copy(self):
        """Copy the selected text."""
        self.central_panel.copy()

    def paste(self):
        """Paste text from the clipboard."""
        self.central_panel.paste()

    def find_or_replace(self):
        """Open the find or replace interface."""
        current_editor = self.central_panel.currentWidget()
        if current_editor is None:
            return
            
        self.find_replace_bar.set_editor(current_editor)
        self.find_replace_bar.toggle(True)

    def go_to_line(self):
        """Moves cursor to the given line number."""
        current_editor = self.central_panel.currentWidget()
        if current_editor is None or not isinstance(current_editor, BaseEditor):
            return

        max_line = max(1, current_editor.lines())
        current_line = current_editor.getCursorPosition()[0] + 1
        
        line = ask_number(self, "Go to Line", "Line number:", value=current_line, min=1, max=max_line)
        if line is not None:
            self.central_panel.go_to_line(line)

    # ─────────────────────────────────────────────
    # View
    # ─────────────────────────────────────────────

    def toggle_left_panel(self):
        logger.info("Toggling left panel")

        if self._left_panel_width() < 5:
            self.set_left_panel_visible(True)
        else:
            self.set_left_panel_visible(False)

    def toggle_right_panel(self):
        logger.info("Toggling right panel")

        if self._right_panel_width() < 5:
            self.set_right_panel_visible(True)
        else:
            self.set_right_panel_visible(False)

    def show_git_panel(self):
        self._show_left_panel("git")

    def show_explorer_panel(self):
        self._show_left_panel("explorer")

    def show_agent_panel(self):
        self._show_right_panel("agent")

    def show_output_panel(self):
        """Show the output panel."""
        self._show_right_panel("output")

    def zoom_in(self):
        """Increase editor zoom."""
        self.central_panel.zoom_in()

    def zoom_out(self):
        """Decrease editor zoom."""
        self.central_panel.zoom_out()

    def reset_zoom(self):
        """Reset editor zoom to the default level."""
        self.central_panel.reset_zoom()
    # ─────────────────────────────────────────────
    # Build
    # ─────────────────────────────────────────────

    def run_file(self):
        """Run interpreted  language scripts"""
        editor = self.central_panel.current_editor()
        if editor is None or not editor.file_path:
            logger.warning("No file selected to run")
            return

        self._show_right_panel("output")
        self.right_panel.output_panel.execute_file(editor.file_path)

    # ─────────────────────────────────────────────
    # Settings
    # ─────────────────────────────────────────────

    def open_preferences(self):
        """Open application preferences."""
        if self.settings_widget == None:
            self.settings_widget = SettingsWidget(self)
        self.settings_widget.show()
        self.settings_widget.raise_()
        self.settings_widget.activateWindow()

    def open_theme_settings(self):
        """Open theme settings."""
        if self.themes_picker == None:
            self.themes_picker = ThemePickerWidget()
        self.themes_picker.show()
        self.themes_picker.raise_()
        self.themes_picker.activateWindow()

    # ─────────────────────────────────────────────
    # About
    # ─────────────────────────────────────────────

    def show_about_dialog(self):
        """Show the About dialog."""
        pass

    def check_for_updates(self):
        """Check for application updates."""
        pass

    # ─────────────────────────────────────────────
    # Help
    # ─────────────────────────────────────────────

    def show_key_shortcuts(self):
        """Open the editor keyboard shortcuts."""
        pass

    def report_issue(self):
        """Open the issue reporting page."""
        pass
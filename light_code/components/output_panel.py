# src/light_code/components/widgets/output_panel.py

import os

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QFrame, QLineEdit, QPlainTextEdit, QLabel, QHBoxLayout 
from light_code.base_widgets.base_widget import BaseWidget
from light_code.components.button import Button
from light_code.services.run_code_service import CodeRunner
from light_code.settings import settings
from light_code.utils.logger import logger


OUTPUT_STYLESHEET = """
    QPlainTextEdit {
        background: #0d1117;
        color: %s;
        border: none;
        selection-background-color: #1f6feb44;
    }
"""
OUTPUT_SUCCESS_COLOR = "#a1f0a1"
OUTPUT_ERROR_COLOR = "#ff0000"

class OutputPanel(BaseWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        logger.info("Initializing OutputPanel")
        self.setObjectName("output_panel")
        self.file_path = None
        self.cwd = None
        
        self.code_runner = CodeRunner(self)
        self.code_runner.output_received.connect(self.show_output)
        self.code_runner.error_received.connect(self.show_error)
        self.code_runner.finished.connect(self.show_finished)

        settings.setting_changed.connect(self._on_setting_changed)
        
        self._setup_ui()

    def apply_font(self):
        f = QFont(settings.get("editor_font_family"))
        f.setPointSize(settings.get("editor_font_size"))
        self.output_view.setFont(f)
    
    def _on_setting_changed(self, key, value):
        if key in ("editor_font_family", "editor_font_size"):
            self.apply_font()

    def _setup_ui(self):
        self.header_frame = QFrame(self)
        self.header_frame.setObjectName("header_frame")
        self.header_frame.setMaximumHeight(30)
        
        self.hdr_frame_layout = QHBoxLayout(self.header_frame)
        self.hdr_frame_layout.setSpacing(0)
        self.hdr_frame_layout.setContentsMargins(0, 0, 0, 0)

        self.file_name_lbl = QLabel(self.header_frame)
        self.file_name_lbl.setObjectName("file_name_lbl")
        self.hdr_frame_layout.addWidget(self.file_name_lbl)
        self.hdr_frame_layout.addStretch()

        self.minimize_btn = Button(text="-")
        self.hdr_frame_layout.addWidget(self.minimize_btn)

        self.output_view = QPlainTextEdit(self)
        self.output_view.setObjectName("output_view")
        self.output_view.setReadOnly(True)

        self.cmd_input = QLineEdit(self)
        self.cmd_input.setObjectName("cmd_input")
        self.cmd_input.setPlaceholderText("Type a command...")
        self.cmd_input.returnPressed.connect(self._on_cmd_input)
        
        self.add(self.header_frame)
        self.add(self.output_view)
        self.add(self.cmd_input)

        self.apply_font()

    def execute_file(self, file_path: str) -> None:
        self.clear_output()
        self.set_file_name(file_path)
        self.file_path = file_path
        self.code_runner.run(file_path)

    def _append(self, text: str):
        self.output_view.insertPlainText(text)
        sb = self.output_view.verticalScrollBar()
        if sb is not None:
            sb.setValue(sb.maximum())

    def show_output(self, text: str, exit_code=0) -> None:
        self.output_view.setStyleSheet(OUTPUT_STYLESHEET % OUTPUT_SUCCESS_COLOR)
        self._append(text)

    def show_error(self, text: str) -> None:
        self.output_view.setStyleSheet(OUTPUT_STYLESHEET % OUTPUT_ERROR_COLOR)
        self._append(text)

    def clear_output(self) -> None:
        self.output_view.clear()

    def show_finished(self, exit_code):
        self._append(f"\n[process finished with exit code {exit_code}]\n")

    def set_file_name(self, path: str) -> None:
        self.file_name_lbl.setText(os.path.basename(path))
        self.file_name_lbl.setToolTip(path)

    def _on_cmd_input(self) -> None:
        command = self.cmd_input.text()
        self.cmd_input.clear()
        if command == "clear" or command == "cls":
            self.clear_output()
            return
        self.run_command(command)
        
    def run_command(self, command: str, path = None) -> None:
        if not path and not self.cwd:
            path = os.path.dirname(self.file_path) if self.file_path else None           
        elif not path and self.cwd:
            path = self.cwd
        self.clear_output()
        self.code_runner.run_command(command, path)

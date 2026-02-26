from __future__ import annotations

from PySide6.QtWidgets import QTextEdit, QVBoxLayout, QWidget


class LogsTab(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        self.box = QTextEdit()
        self.box.setReadOnly(True)
        layout.addWidget(self.box)

    def append(self, message: str) -> None:
        self.box.append(message)

from __future__ import annotations

from PySide6.QtWidgets import QFormLayout, QLineEdit, QPushButton, QVBoxLayout, QWidget


class RiskTab(QWidget):
    def __init__(self, controller) -> None:
        super().__init__()
        self.controller = controller
        self.inputs: dict[str, QLineEdit] = {}
        layout = QVBoxLayout(self)
        form = QFormLayout()
        for key in ["max_concurrent_positions", "margin_usdt", "default_leverage", "check_interval_sec"]:
            field = QLineEdit(str(controller.get_setting(key) or ""))
            self.inputs[key] = field
            form.addRow(key, field)
        save_btn = QPushButton("Save Risk Settings")
        save_btn.clicked.connect(self._save)
        layout.addLayout(form)
        layout.addWidget(save_btn)

    def _save(self) -> None:
        for key, field in self.inputs.items():
            self.controller.set_setting(key, field.text())

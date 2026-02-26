from __future__ import annotations

from PySide6.QtWidgets import QFormLayout, QLineEdit, QPushButton, QVBoxLayout, QWidget


class StrategyTab(QWidget):
    def __init__(self, controller) -> None:
        super().__init__()
        self.controller = controller
        self.inputs: dict[str, QLineEdit] = {}
        layout = QVBoxLayout(self)
        form = QFormLayout()
        for key in ["ema_period", "rsi_period", "rsi_long_threshold", "rsi_short_threshold", "tp_margin_pct", "sl_margin_pct"]:
            field = QLineEdit(str(controller.get_setting(key) or ""))
            self.inputs[key] = field
            form.addRow(key, field)
        save_btn = QPushButton("Save Strategy Settings")
        save_btn.clicked.connect(self._save)
        layout.addLayout(form)
        layout.addWidget(save_btn)

    def _save(self) -> None:
        for key, field in self.inputs.items():
            self.controller.set_setting(key, field.text())

from __future__ import annotations

from PySide6.QtWidgets import QFormLayout, QLineEdit, QPushButton, QVBoxLayout, QWidget


class FiltersTab(QWidget):
    def __init__(self, controller) -> None:
        super().__init__()
        self.controller = controller
        self.inputs: dict[str, QLineEdit] = {}
        layout = QVBoxLayout(self)
        form = QFormLayout()
        for key in ["max_spread_pct", "min_atr_pct", "max_atr_pct", "min_candle_volume"]:
            field = QLineEdit(str(controller.get_setting(key) or ""))
            self.inputs[key] = field
            form.addRow(key, field)
        save_btn = QPushButton("Save Filter Settings")
        save_btn.clicked.connect(self._save)
        layout.addLayout(form)
        layout.addWidget(save_btn)

    def _save(self) -> None:
        for key, field in self.inputs.items():
            self.controller.set_setting(key, field.text())

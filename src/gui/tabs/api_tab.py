from __future__ import annotations

from PySide6.QtWidgets import QFormLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget


class ApiTab(QWidget):
    def __init__(self, controller) -> None:
        super().__init__()
        self.controller = controller
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.exchange = QLineEdit("binance")
        self.api_key = QLineEdit()
        self.api_secret = QLineEdit()
        self.password = QLineEdit()
        form.addRow("Exchange", self.exchange)
        form.addRow("API Key", self.api_key)
        form.addRow("API Secret", self.api_secret)
        form.addRow("Password", self.password)
        layout.addLayout(form)
        save_btn = QPushButton("Save Credentials")
        test_btn = QPushButton("Test API")
        self.status = QLabel("No test yet")
        save_btn.clicked.connect(self._save)
        test_btn.clicked.connect(self._test)
        layout.addWidget(save_btn)
        layout.addWidget(test_btn)
        layout.addWidget(self.status)

    def _save(self) -> None:
        self.controller.save_api_credentials(self.exchange.text(), self.api_key.text(), self.api_secret.text(), self.password.text())
        self.status.setText("Saved")

    def _test(self) -> None:
        ok = self.controller.test_api(self.exchange.text())
        self.status.setText("OK" if ok else "Failed")

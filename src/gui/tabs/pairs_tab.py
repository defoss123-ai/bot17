from __future__ import annotations

from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QWidget,
)


class PairsTab(QWidget):
    def __init__(self, controller) -> None:
        super().__init__()
        self.controller = controller
        layout = QGridLayout(self)

        self.exchange_input = QLineEdit("binance")
        self.symbol_input = QLineEdit("BTC/USDT:USDT")
        add_btn = QPushButton("Add Pair")
        add_btn.clicked.connect(self._add_pair)

        top = QHBoxLayout()
        top.addWidget(QLabel("Exchange"))
        top.addWidget(self.exchange_input)
        top.addWidget(QLabel("Symbol"))
        top.addWidget(self.symbol_input)
        top.addWidget(add_btn)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "Exchange", "Symbol", "Status", "Autostart"])

        controls = QHBoxLayout()
        for label, handler in [
            ("Start", self._start_pair),
            ("Stop", self._stop_pair),
            ("Delete", self._delete_pair),
            ("Start All", controller.start_all_pairs),
            ("Stop All", controller.stop_all_pairs),
            ("Close Position", self._close_position),
            ("Reset Error", self._reset_error),
        ]:
            btn = QPushButton(label)
            btn.clicked.connect(handler)
            controls.addWidget(btn)

        layout.addLayout(top, 0, 0)
        layout.addWidget(self.table, 1, 0)
        layout.addLayout(controls, 2, 0)

    def refresh(self) -> None:
        rows = self.controller.list_pairs()
        self.table.setRowCount(len(rows))
        for i, pair in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(str(pair.id)))
            self.table.setItem(i, 1, QTableWidgetItem(pair.exchange))
            self.table.setItem(i, 2, QTableWidgetItem(pair.symbol))
            self.table.setItem(i, 3, QTableWidgetItem(pair.status))
            self.table.setItem(i, 4, QTableWidgetItem("Yes" if pair.autostart else "No"))

    def _current_pair_id(self) -> int | None:
        row = self.table.currentRow()
        if row < 0:
            return None
        cell = self.table.item(row, 0)
        return int(cell.text()) if cell else None

    def _add_pair(self) -> None:
        self.controller.add_pair(self.exchange_input.text(), self.symbol_input.text())
        self.refresh()

    def _start_pair(self) -> None:
        pair_id = self._current_pair_id()
        if pair_id is not None:
            self.controller.set_pair_status(pair_id, "RUNNING")
            self.refresh()

    def _stop_pair(self) -> None:
        pair_id = self._current_pair_id()
        if pair_id is not None:
            self.controller.set_pair_status(pair_id, "STOPPED")
            self.refresh()

    def _delete_pair(self) -> None:
        pair_id = self._current_pair_id()
        if pair_id is not None:
            self.controller.delete_pair(pair_id)
            self.refresh()

    def _close_position(self) -> None:
        pair_id = self._current_pair_id()
        if pair_id is not None:
            self.controller.force_close_pair_position(pair_id)
            self.refresh()

    def _reset_error(self) -> None:
        pair_id = self._current_pair_id()
        if pair_id is not None:
            self.controller.reset_pair_error(pair_id)
            self.refresh()

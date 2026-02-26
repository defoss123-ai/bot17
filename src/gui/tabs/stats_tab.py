from __future__ import annotations

from PySide6.QtWidgets import QLabel, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget


class StatsTab(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        self.summary = QLabel("No data")
        self.daily = QTableWidget(0, 3)
        self.daily.setHorizontalHeaderLabels(["Day", "Trades", "PnL"])
        layout.addWidget(self.summary)
        layout.addWidget(self.daily)

    def update_stats(self, stats: dict) -> None:
        self.summary.setText(
            f"Trades: {int(stats.get('trades', 0))} | PnL: {stats.get('total_pnl', 0):.2f} | "
            f"Win Rate: {stats.get('win_rate', 0):.2f}% | Avg Return: {stats.get('avg_return', 0):.2f}%"
        )
        rows = stats.get("daily", [])
        self.daily.setRowCount(len(rows))
        for i, row in enumerate(rows):
            self.daily.setItem(i, 0, QTableWidgetItem(str(row["day"])))
            self.daily.setItem(i, 1, QTableWidgetItem(str(row["trades"])))
            self.daily.setItem(i, 2, QTableWidgetItem(f"{row['pnl']:.2f}"))

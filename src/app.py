from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from src.gui.main_window import MainWindow
from src.storage.db import init_db
from src.storage.repository import Repository


def main() -> int:
    init_db()
    repository = Repository()
    repository.ensure_default_settings()

    app = QApplication(sys.argv)
    window = MainWindow(repository)
    window.resize(1200, 760)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())

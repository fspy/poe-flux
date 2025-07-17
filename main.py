import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from poe_flux.config.app_config import AppConfig
from poe_flux.ui.main_window import MainWindow


def get_resource_path(relative_path: str) -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / relative_path
    return Path(relative_path)


def main():
    app = QApplication(sys.argv)

    config_file_path = get_resource_path("config/app_config.ini")
    app_config = AppConfig.load_from_file(config_file_path)

    if not config_file_path.exists():
        app_config.save_to_file(config_file_path)
        print(
            f"Warning: Config file not found at {config_file_path}. Using default settings."
        )

    window = MainWindow(app_config)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()

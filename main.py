#!/usr/bin/env python3
"""
DeepSeek API 用量桌面悬浮窗
"""
import sys
import os
import traceback
from pathlib import Path

# 崩溃日志
LOG_FILE = Path.home() / ".deepseek-widget" / "crash.log"
try:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
except Exception:
    pass


def write_log(msg: str):
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(str(msg) + "\n")
    except Exception:
        pass


def main():
    write_log("=== Starting DeepSeekWidget ===")
    write_log(f"Python: {sys.version}")
    write_log(f"argv: {sys.argv}")

    try:
        from PySide6.QtWidgets import QApplication, QMessageBox
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QFont
        from src.data.config import Config
        from src.api.client import DeepSeekClient, APIError
        from src.ui.widget import FloatingWidget
        from src.ui.tray import TrayManager
        from src.ui.settings import SettingsDialog

        write_log("Imports OK")
    except Exception as e:
        write_log(f"IMPORT ERROR: {e}")
        write_log(traceback.format_exc())
        raise

    # ---- resource path ----
    def resource_path(relative_path: str) -> Path:
        try:
            base = Path(sys._MEIPASS)
        except AttributeError:
            base = Path(__file__).parent
        return base / relative_path

    # ---- styles ----
    def load_styles(app: QApplication):
        qss_path = resource_path("src/resources/styles.qss")
        write_log(f"QSS path: {qss_path}, exists={qss_path.exists()}")
        if qss_path.exists():
            with open(qss_path, "r", encoding="utf-8") as f:
                app.setStyleSheet(f.read())
            write_log("QSS loaded")

    # ---- settings dialog ----
    def show_settings_dialog(config, parent=None):
        dialog = SettingsDialog(config, parent)
        return dialog.exec() == SettingsDialog.Accepted

    # ---- app init ----
    write_log("Configuring app...")
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("DeepSeek API Widget")
    app.setOrganizationName("DeepSeekWidget")
    app.setFont(QFont("Segoe UI", 10))

    load_styles(app)
    write_log("App created")

    # ---- config ----
    config = Config()
    write_log(f"Config loaded, has_api_key={config.has_api_key()}")

    if not config.has_api_key():
        write_log("Showing settings dialog (no API key)")
        if not show_settings_dialog(config):
            write_log("User cancelled settings")
            sys.exit(0)
        write_log("Settings saved")

    # ---- client ----
    client = DeepSeekClient(config.api_key)
    client.user_token = config.user_token
    write_log("Client created")

    try:
        client.get_balance()
        write_log("API key valid")
    except APIError as e:
        write_log(f"API key invalid: {e}")
        reply = QMessageBox.warning(
            None, "API Key Invalid",
            f"Cannot connect:\n{e}\n\nRe-configure?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            if not show_settings_dialog(config):
                sys.exit(0)
            client = DeepSeekClient(config.api_key)
        else:
            sys.exit(0)

    # ---- widget ----
    write_log("Creating widget...")
    widget = FloatingWidget(config, client)
    write_log("Widget created")

    # ---- tray ----
    tray = TrayManager()
    tray.on("show", widget.show_window)
    tray.on("quit", app.quit)
    tray.on("refresh", widget.refresh_data)

    def _open_settings():
        old_key = config.api_key
        old_interval = config.refresh_interval
        if show_settings_dialog(config):
            if config.api_key != old_key:
                widget.set_api_client(DeepSeekClient(config.api_key))
            if config.refresh_interval != old_interval:
                widget.update_timer_interval()
            # Sync user_token to client
            widget._client.user_token = config.user_token
            widget.refresh_data()

    tray.on("settings", _open_settings)
    widget.set_tray(tray)
    tray.show()

    write_log("Showing window...")
    widget.show()
    widget.refresh_data()
    write_log("Entering event loop")

    sys.exit(app.exec())


if __name__ == "__main__":
    try:
        main()
    except Exception:
        msg = f"UNHANDLED EXCEPTION:\n{traceback.format_exc()}"
        write_log(msg)
        print(msg, file=sys.stderr)
        # Optionally show a message box so user knows something happened
        try:
            from PySide6.QtWidgets import QApplication, QMessageBox
            _app = QApplication.instance() or QApplication(sys.argv)
            QMessageBox.critical(None, "DeepSeek Widget Error",
                                 f"Application crashed:\n{traceback.format_exc()}")
        except Exception:
            pass
        sys.exit(1)

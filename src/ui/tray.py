from PySide6.QtWidgets import QSystemTrayIcon, QMenu
from PySide6.QtGui import QIcon, QAction, QPixmap, QPainter, QColor, QBrush
from PySide6.QtCore import Qt


class TrayManager:
    """系统托盘管理"""

    def __init__(self, parent=None):
        self._parent = parent
        self._tray = None
        self._callbacks = {}
        self._setup()

    def _setup(self):
        self._tray = QSystemTrayIcon(self._parent)

        # 创建图标
        pm = QPixmap(16, 16)
        pm.fill(QColor(0, 0, 0, 0))
        painter = QPainter(pm)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QBrush(QColor(0, 210, 255)))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(1, 1, 14, 14)
        painter.end()
        icon = QIcon(pm)

        self._tray.setIcon(icon)
        self._tray.setToolTip("DeepSeek API Widget")

        # 构建菜单
        menu = QMenu()

        show_action = QAction("显示窗口", self._parent)
        show_action.triggered.connect(self._on_show)
        menu.addAction(show_action)

        refresh_action = QAction("刷新数据", self._parent)
        refresh_action.triggered.connect(self._on_refresh)
        menu.addAction(refresh_action)

        menu.addSeparator()

        settings_action = QAction("设置", self._parent)
        settings_action.triggered.connect(self._on_settings)
        menu.addAction(settings_action)

        menu.addSeparator()

        quit_action = QAction("退出", self._parent)
        quit_action.triggered.connect(self._on_quit)
        menu.addAction(quit_action)

        self._tray.setContextMenu(menu)
        self._tray.activated.connect(self._on_activated)

    def on(self, event: str, callback):
        """注册回调: 'show', 'quit', 'refresh', 'settings'"""
        self._callbacks[event] = callback

    def _on_show(self):
        cb = self._callbacks.get("show")
        if cb:
            cb()

    def _on_quit(self):
        cb = self._callbacks.get("quit")
        if cb:
            cb()

    def _on_refresh(self):
        cb = self._callbacks.get("refresh")
        if cb:
            cb()

    def _on_settings(self):
        cb = self._callbacks.get("settings")
        if cb:
            cb()

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._on_show()

    def show(self):
        self._tray.show()

    def hide(self):
        self._tray.hide()

    def set_tooltip(self, text: str):
        self._tray.setToolTip(text)

    def show_message(self, title: str, message: str, icon=None):
        self._tray.showMessage(
            title, message,
            icon or QSystemTrayIcon.Information, 3000
        )

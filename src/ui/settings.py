import sys

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QSlider, QCheckBox, QWidget
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import (
    QPainter, QPainterPath, QColor, QPen, QBrush, QLinearGradient, QFont
)


def set_auto_start(enabled: bool):
    """设置开机自启动（Windows 注册表）"""
    try:
        import winreg
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0,
                             winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE)
        if enabled and getattr(sys, 'frozen', False):
            winreg.SetValueEx(key, "DeepSeekWidget", 0, winreg.REG_SZ, sys.executable)
        else:
            try:
                winreg.DeleteValue(key, "DeepSeekWidget")
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
    except Exception:
        pass


class GlassDialog(QDialog):
    """带毛玻璃背景的对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._corner_radius = 12

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        rect = self.rect()
        path = QPainterPath()
        path.addRoundedRect(
            float(rect.x()), float(rect.y()),
            float(rect.width()), float(rect.height()),
            self._corner_radius, self._corner_radius
        )

        # 主背景
        painter.setBrush(QBrush(QColor(22, 22, 40, 240)))
        painter.setPen(Qt.NoPen)
        painter.drawPath(path)

        # 顶部高光
        painter.setClipPath(path)
        h = rect.height() * 0.35
        grad = QLinearGradient(0, 0, 0, h)
        grad.setColorAt(0, QColor(255, 255, 255, 20))
        grad.setColorAt(1, QColor(255, 255, 255, 0))
        painter.setBrush(QBrush(grad))
        painter.drawRect(rect)
        painter.setClipping(False)

        # 描边
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(QColor(255, 255, 255, 18), 1))
        painter.drawPath(path)


class SettingsDialog(GlassDialog):
    """设置对话框"""
    saved = Signal(str, int, int)

    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.setObjectName("SettingsDialog")
        self._config = config
        self.setWindowTitle("设置")
        self.setFixedSize(380, 380)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self._setup_ui()
        self._load_config()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        # Title
        title = QLabel("设置")
        title.setStyleSheet("font-size: 17px; font-weight: 700; color: white; margin-bottom: 4px;")
        layout.addWidget(title)

        # API Key
        key_label = QLabel("API Key")
        key_label.setStyleSheet("color: rgba(255,255,255,0.8); font-size: 12px; font-weight: 500;")
        layout.addWidget(key_label)

        self._key_input = QLineEdit()
        self._key_input.setPlaceholderText("sk-...")
        self._key_input.setEchoMode(QLineEdit.Password)
        self._key_input.setStyleSheet("""
            QLineEdit {
                background: rgba(255,255,255,0.1);
                border: 1px solid rgba(255,255,255,0.15);
                border-radius: 6px;
                padding: 10px 12px;
                color: white;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 1px solid #00d2ff;
                background: rgba(255,255,255,0.13);
            }
        """)
        layout.addWidget(self._key_input)

        # Show/Hide key toggle
        toggle_row = QHBoxLayout()
        self._show_btn = QPushButton("显示")
        self._show_btn.setFixedWidth(60)
        self._show_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: 1px solid rgba(255,255,255,0.15);
                border-radius: 4px;
                padding: 4px 8px;
                color: rgba(255,255,255,0.6);
                font-size: 11px;
            }
            QPushButton:hover {
                background: rgba(255,255,255,0.08);
            }
        """)
        self._show_btn.clicked.connect(self._toggle_key_visibility)
        toggle_row.addStretch()
        toggle_row.addWidget(self._show_btn)
        layout.addLayout(toggle_row)

        # Refresh interval
        interval_label = QLabel("刷新间隔")
        interval_label.setStyleSheet("color: rgba(255,255,255,0.8); font-size: 12px; font-weight: 500;")
        layout.addWidget(interval_label)

        interval_row = QHBoxLayout()
        self._interval_slider = QSlider(Qt.Horizontal)
        self._interval_slider.setRange(10, 120)
        self._interval_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: rgba(255,255,255,0.12);
                height: 4px;
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                background: #00d2ff;
                width: 16px;
                height: 16px;
                margin: -6px 0;
                border-radius: 8px;
            }
            QSlider::sub-page:horizontal {
                background: #00d2ff;
                border-radius: 2px;
            }
        """)
        self._interval_label = QLabel("30 秒")
        self._interval_label.setFixedWidth(50)
        self._interval_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self._interval_label.setStyleSheet("color: rgba(255,255,255,0.7); font-size: 12px;")
        interval_row.addWidget(self._interval_slider)
        interval_row.addWidget(self._interval_label)
        layout.addLayout(interval_row)
        self._interval_slider.valueChanged.connect(
            lambda v: self._interval_label.setText(f"{v} 秒")
        )

        # Opacity
        opacity_label = QLabel("透明度")
        opacity_label.setStyleSheet("color: rgba(255,255,255,0.8); font-size: 12px; font-weight: 500;")
        layout.addWidget(opacity_label)

        opacity_row = QHBoxLayout()
        self._opacity_slider = QSlider(Qt.Horizontal)
        self._opacity_slider.setRange(40, 100)
        self._opacity_slider.setStyleSheet(self._interval_slider.styleSheet())
        self._opacity_label = QLabel("85%")
        self._opacity_label.setFixedWidth(50)
        self._opacity_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self._opacity_label.setStyleSheet("color: rgba(255,255,255,0.7); font-size: 12px;")
        opacity_row.addWidget(self._opacity_slider)
        opacity_row.addWidget(self._opacity_label)
        layout.addLayout(opacity_row)
        self._opacity_slider.valueChanged.connect(
            lambda v: self._opacity_label.setText(f"{v}%")
        )

        # Guide link
        guide = QLabel(
            '💡 在 <a style="color:#00d2ff; text-decoration:none;" '
            'href="https://platform.deepseek.com">platform.deepseek.com</a> '
            "→ API Keys 创建"
        )
        guide.setOpenExternalLinks(True)
        guide.setStyleSheet("font-size: 11px; color: rgba(255,255,255,0.35); padding-top: 4px;")
        layout.addWidget(guide)

        # Auto-start
        self._auto_start_cb = QCheckBox("开机自启动")
        self._auto_start_cb.setStyleSheet("""
            QCheckBox {
                color: rgba(255,255,255,0.5);
                font-size: 11px;
                spacing: 6px;
            }
            QCheckBox::indicator {
                width: 14px;
                height: 14px;
                border-radius: 3px;
                border: 1px solid rgba(255,255,255,0.2);
                background: rgba(255,255,255,0.06);
            }
            QCheckBox::indicator:checked {
                background: #00d2ff;
                border: 1px solid #00d2ff;
            }
        """)
        layout.addWidget(self._auto_start_cb)

        layout.addStretch()

        # Buttons
        btn_row = QHBoxLayout()
        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 6px;
                padding: 10px 24px;
                color: rgba(255,255,255,0.6);
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: rgba(255,255,255,0.1);
            }
        """)
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("保存")
        save_btn.setStyleSheet("""
            QPushButton {
                background: rgba(0, 210, 255, 0.15);
                border: 1px solid rgba(0, 210, 255, 0.3);
                border-radius: 6px;
                padding: 10px 24px;
                color: #00d2ff;
                font-size: 13px;
                font-weight: 700;
            }
            QPushButton:hover {
                background: rgba(0, 210, 255, 0.25);
            }
        """)
        save_btn.clicked.connect(self._on_save)

        btn_row.addStretch()
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(save_btn)
        layout.addLayout(btn_row)

    def _load_config(self):
        self._key_input.setText(self._config.api_key)
        self._interval_slider.setValue(self._config.refresh_interval)
        self._opacity_slider.setValue(int(self._config.opacity * 100))
        self._auto_start_cb.setChecked(self._config.auto_start)

    def _toggle_key_visibility(self):
        if self._key_input.echoMode() == QLineEdit.Password:
            self._key_input.setEchoMode(QLineEdit.Normal)
            self._show_btn.setText("隐藏")
        else:
            self._key_input.setEchoMode(QLineEdit.Password)
            self._show_btn.setText("显示")

    def _on_save(self):
        self._config.api_key = self._key_input.text().strip()
        self._config.refresh_interval = self._interval_slider.value()
        self._config.opacity = self._opacity_slider.value() / 100.0
        self._config.auto_start = self._auto_start_cb.isChecked()
        set_auto_start(self._config.auto_start)
        self.saved.emit(
            self._config.api_key,
            self._config.refresh_interval,
            self._opacity_slider.value(),
        )
        self.accept()

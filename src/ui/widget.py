from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QGraphicsDropShadowEffect, QFrame
)
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint, QTime
from PySide6.QtGui import (
    QPainter, QPainterPath, QColor, QPen, QBrush,
    QLinearGradient, QMouseEvent
)

from .panels import BalancePanel
from ..api.client import DeepSeekClient, BalanceInfo, APIError


class GlassWidget(QWidget):
    """毛玻璃效果的基础容器"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._corner_radius = 12
        self._bg_color = QColor(16, 16, 35, 215)
        self._border_color = QColor(255, 255, 255, 18)
        self._highlight_color = QColor(255, 255, 255, 22)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)

        rect = self.rect()
        path = QPainterPath()
        path.addRoundedRect(float(rect.x()), float(rect.y()),
                            float(rect.width()), float(rect.height()),
                            self._corner_radius, self._corner_radius)

        # 主背景
        painter.setBrush(QBrush(self._bg_color))
        painter.setPen(Qt.NoPen)
        painter.drawPath(path)

        # 顶部高光
        painter.setClipPath(path)
        highlight_h = rect.height() * 0.35
        grad = QLinearGradient(0, 0, 0, highlight_h)
        grad.setColorAt(0, self._highlight_color)
        grad.setColorAt(1, QColor(255, 255, 255, 0))
        painter.setBrush(QBrush(grad))
        painter.drawRect(rect.x(), rect.y(), rect.width(), int(highlight_h))
        painter.setClipping(False)

        # 描边
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(self._border_color, 1))
        painter.drawPath(path)


class FloatingWidget(QWidget):
    """主悬浮窗"""

    WIDTH = 320
    HEIGHT = 200

    OPACITY_HOVER = 0.95
    OPACITY_IDLE = 0.70

    def __init__(self, config, client: DeepSeekClient):
        super().__init__()
        self._config = config
        self._client = client

        # 窗口标志
        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setObjectName("FloatingWidget")
        self.setFixedSize(self.WIDTH, self.HEIGHT)

        # 阴影
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setColor(QColor(0, 0, 0, 120))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)

        # 拖动状态
        self._dragging = False
        self._drag_pos = QPoint()

        # 动画
        self._opacity_anim = QPropertyAnimation(self, b"windowOpacity")
        self._opacity_anim.setDuration(200)
        self._opacity_anim.setEasingCurve(QEasingCurve.OutCubic)

        # 初始化 UI
        self._setup_ui()
        self._setup_timer()

        # 初始透明度
        self.setWindowOpacity(self.OPACITY_IDLE)

        # 加载上次位置
        self._load_position()

    def _setup_ui(self):
        # 外层容器
        self._container = GlassWidget(self)
        self._container.setObjectName("GlassContainer")
        self._container.setGeometry(0, 0, self.WIDTH, self.HEIGHT)

        layout = QVBoxLayout(self._container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # === 标题栏 ===
        title_bar = QWidget()
        title_bar.setObjectName("TitleBar")
        title_bar.setFixedHeight(34)
        title_layout = QHBoxLayout(title_bar)
        title_layout.setContentsMargins(12, 0, 6, 0)
        title_layout.setSpacing(0)

        title_label = QLabel("DeepSeek API")
        title_label.setObjectName("TitleLabel")
        title_layout.addWidget(title_label)
        title_layout.addStretch()

        self._min_btn = QPushButton("—")
        self._min_btn.setProperty("class", "TitleButton")
        self._min_btn.clicked.connect(self._minimize_to_tray)

        self._close_btn = QPushButton("✕")
        self._close_btn.setObjectName("CloseButton")
        self._close_btn.setProperty("class", "TitleButton")
        self._close_btn.clicked.connect(self._quit_app)

        title_layout.addWidget(self._min_btn)
        title_layout.addWidget(self._close_btn)

        layout.addWidget(title_bar)

        # === 余额卡片 ===
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(4, 4, 4, 4)
        content_layout.setSpacing(6)

        self._balance_panel = BalancePanel()
        self._balance_panel.doubleClicked.connect(self._manual_refresh)
        content_layout.addWidget(self._balance_panel)

        # 底部状态
        self._status_bar = QLabel("就绪")
        self._status_bar.setObjectName("StatusBar")
        content_layout.addWidget(self._status_bar)

        content_layout.addStretch()
        layout.addWidget(content)

        # 拖动
        title_bar.mousePressEvent = self._title_mouse_press
        title_bar.mouseMoveEvent = self._title_mouse_move
        title_bar.mouseReleaseEvent = self._title_mouse_release

    def _setup_timer(self):
        self._timer = QTimer()
        self._timer.timeout.connect(self._auto_refresh)
        interval = max(self._config.refresh_interval, 10) * 1000
        self._timer.start(interval)

    def _load_position(self):
        pos = self._config.window_pos
        if pos:
            self.move(pos[0], pos[1])
        else:
            screen = self.screen().geometry() if self.screen() else None
            if screen:
                x = screen.width() - self.WIDTH - 20
                y = 60
                self.move(x, y)

    # === 鼠标事件（拖动） ===
    def _title_mouse_press(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self._dragging = True
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def _title_mouse_move(self, event: QMouseEvent):
        if self._dragging and event.buttons() == Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def _title_mouse_release(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self._dragging = False
            self._config.set_window_pos(self.x(), self.y())
            event.accept()

    # === 透明度动画 ===
    def enterEvent(self, event):
        self._animate_opacity(self.OPACITY_HOVER)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._animate_opacity(self.OPACITY_IDLE)
        super().leaveEvent(event)

    def _animate_opacity(self, target: float):
        self._opacity_anim.stop()
        self._opacity_anim.setStartValue(self.windowOpacity())
        self._opacity_anim.setEndValue(target)
        self._opacity_anim.start()

    # === 数据刷新 ===
    def refresh_data(self):
        self._do_refresh()
        self._update_timer_interval()

    def _auto_refresh(self):
        self._do_refresh()

    def _manual_refresh(self):
        self._do_refresh()
        self._status_bar.setText(f"已刷新  {QTime.currentTime().toString('HH:mm:ss')}")

    def _do_refresh(self):
        if not self._client:
            self._status_bar.setText("未配置 API Key")
            return

        try:
            info = self._client.get_balance()
            self._balance_panel.update_balance(info)
            self._balance_panel.set_update_time(
                f"上次更新: {QTime.currentTime().toString('HH:mm:ss')}"
            )
            self._update_tray_tooltip(info)
            self._status_bar.setText(f"已更新  {QTime.currentTime().toString('HH:mm:ss')}")

            # 若有 userToken，同步查询本月消耗
            if self._client.user_token:
                try:
                    cost = self._client.get_platform_cost()
                    self._balance_panel.update_cost(cost)
                except APIError:
                    pass
        except APIError as e:
            self._status_bar.setText(f"更新失败: {e}")
        except Exception as e:
            self._status_bar.setText(f"错误: {e}")

    def _update_timer_interval(self):
        self._timer.setInterval(max(self._config.refresh_interval, 10) * 1000)

    def _update_tray_tooltip(self, info: BalanceInfo):
        if hasattr(self, '_tray') and self._tray:
            self._tray.set_tooltip(f"DeepSeek · ¥{info.total_balance}")

    # === 窗口控制 ===
    def _minimize_to_tray(self):
        self.hide()

    def _quit_app(self):
        from PySide6.QtWidgets import QApplication
        QApplication.quit()

    def show_window(self):
        self.show()
        self.raise_()
        self.activateWindow()
        self._do_refresh()

    def set_tray(self, tray):
        self._tray = tray

    def set_api_client(self, client: DeepSeekClient):
        self._client = client

    def update_timer_interval(self):
        self._update_timer_interval()

    def closeEvent(self, event):
        self._config.set_window_pos(self.x(), self.y())
        event.accept()

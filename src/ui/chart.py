from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QHBoxLayout
from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import QPainter, QPainterPath, QColor, QPen, QBrush, QFont


class TrendChart(QWidget):
    """简洁的用量趋势折线图"""

    WIDTH = 260
    HEIGHT = 60

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(self.WIDTH, self.HEIGHT)
        self._data: list[dict] = []
        self._max_value = 0

    def set_data(self, daily_usage: list):
        self._data = daily_usage
        self._max_value = max((d["total_tokens"] for d in daily_usage), default=0)
        self.update()

    def paintEvent(self, event):
        if not self._data:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(QColor(255, 255, 255, 40))
            painter.setFont(QFont("Segoe UI", 10))
            painter.drawText(self.rect(), Qt.AlignCenter, "暂无数据")
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()
        padding = 8
        chart_w = w - padding * 2
        chart_h = h - padding * 2

        points = []
        count = len(self._data)
        if count < 2:
            return

        for i, d in enumerate(self._data):
            x = padding + (i / max(count - 1, 1)) * chart_w
            ratio = max(d["total_tokens"], 0) / max(self._max_value, 1)
            y = padding + chart_h - ratio * chart_h
            points.append(QPointF(x, y))

        # 填充渐变区域
        if len(points) >= 2:
            path = QPainterPath()
            path.moveTo(points[0])
            for pt in points[1:]:
                path.lineTo(pt)
            path.lineTo(points[-1].x(), padding + chart_h)
            path.lineTo(points[0].x(), padding + chart_h)
            path.closeSubpath()

            gradient = painter.pen().color().lighter()
            painter.setBrush(QBrush(QColor(0, 210, 255, 30)))
            painter.setPen(Qt.NoPen)
            painter.drawPath(path)

        # 画折线
        if len(points) >= 2:
            pen = QPen(QColor(0, 210, 255), 1.5)
            pen.setCapStyle(Qt.RoundCap)
            pen.setJoinStyle(Qt.RoundJoin)
            painter.setPen(pen)
            painter.setBrush(Qt.NoBrush)

            path = QPainterPath()
            path.moveTo(points[0])
            for pt in points[1:]:
                path.lineTo(pt)
            painter.drawPath(path)

        # 画数据点
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(QColor(0, 210, 255)))
        for pt in points:
            painter.drawEllipse(pt, 2.5, 2.5)

        # 画第一个和最后一个点的日期标签
        painter.setPen(QColor(255, 255, 255, 60))
        painter.setFont(QFont("Segoe UI", 8))
        first_date = self._data[0]["date"][5:]  # MM-DD
        last_date = self._data[-1]["date"][5:]
        painter.drawText(
            QRectF(points[0].x() - 20, h - 12, 40, 10),
            Qt.AlignCenter, first_date
        )
        painter.drawText(
            QRectF(points[-1].x() - 20, h - 12, 40, 10),
            Qt.AlignCenter, last_date
        )


class ChartCard(QWidget):
    """包含标题的趋势图卡片"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setProperty("class", "Card")
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 8)
        layout.setSpacing(6)

        title_row = QHBoxLayout()
        title = QLabel("7日用量趋势")
        title.setProperty("class", "CardTitle")
        title_row.addWidget(title)
        title_row.addStretch()
        layout.addLayout(title_row)

        self._chart = TrendChart()
        layout.addWidget(self._chart, alignment=Qt.AlignCenter)

    def set_data(self, daily_usage: list):
        self._chart.set_data(daily_usage)
        self.setVisible(len(daily_usage) > 1)

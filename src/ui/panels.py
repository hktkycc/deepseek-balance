from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
)
from PySide6.QtCore import Qt, Signal

from ..api.client import BalanceInfo


class BalancePanel(QFrame):
    """余额展示卡片"""
    doubleClicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setProperty("class", "Card")
        self.setObjectName("BalanceCard")
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 6)
        layout.setSpacing(4)

        # 标题行
        title_row = QHBoxLayout()
        title = QLabel("账户余额")
        title.setProperty("class", "CardTitle")
        self._status_label = QLabel()
        self._status_label.setObjectName("BalanceAvailable")
        self._status_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        title_row.addWidget(title)
        title_row.addStretch()
        title_row.addWidget(self._status_label)
        layout.addLayout(title_row)

        # 余额数值
        value_row = QHBoxLayout()
        value_row.setSpacing(2)
        currency = QLabel("¥")
        currency.setObjectName("BalanceCurrency")
        self._balance_value = QLabel("0.00")
        self._balance_value.setObjectName("BalanceValue")
        value_row.addWidget(currency)
        value_row.addWidget(self._balance_value)
        value_row.addStretch()
        layout.addLayout(value_row)

        # 余额明细
        detail_row = QHBoxLayout()
        detail_row.setSpacing(16)

        self._granted_label = QLabel("赠送: ¥0.00")
        self._granted_label.setProperty("class", "BalanceSubLabel")
        self._topped_up_label = QLabel("充值: ¥0.00")
        self._topped_up_label.setProperty("class", "BalanceSubLabel")
        detail_row.addWidget(self._granted_label)
        detail_row.addWidget(self._topped_up_label)
        detail_row.addStretch()
        layout.addLayout(detail_row)

        # 当月消耗
        self._cost_label = QLabel("本月消耗: ¥0.00")
        self._cost_label.setProperty("class", "BalanceSubLabel")
        layout.addWidget(self._cost_label)

        # 更新状态
        self._update_label = QLabel()
        self._update_label.setObjectName("StatusBar")
        layout.addWidget(self._update_label)

    def update_balance(self, info: BalanceInfo):
        self._balance_value.setText(info.total_balance)
        self._granted_label.setText(f"赠送: ¥{info.granted_balance}")
        self._topped_up_label.setText(f"充值: ¥{info.topped_up_balance}")

        total = float(info.total_balance)
        if total <= 1:
            self._status_label.setText("⚠ 余额不足")
            self._status_label.setObjectName("BalanceWarning")
        elif total <= 10:
            self._status_label.setText("⚠ 即将用尽")
            self._status_label.setObjectName("BalanceWarning")
        else:
            self._status_label.setText("● 余额充足")
            self._status_label.setObjectName("BalanceAvailable")

        self._status_label.style().unpolish(self._status_label)
        self._status_label.style().polish(self._status_label)

    def set_update_time(self, text: str):
        self._update_label.setText(text)

    def update_cost(self, cost_yuan: float):
        self._cost_label.setText(f"本月消耗: ¥{cost_yuan:.2f}")

    def mouseDoubleClickEvent(self, event):
        super().mouseDoubleClickEvent(event)
        self.doubleClicked.emit()

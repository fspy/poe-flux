from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from poe_flux.data.enums import TradeStatus
from poe_flux.data.models import Trade


class TradeWidget(QFrame):
    hold_trade = Signal(str)
    invite_trade = Signal(str)
    initiate_trade = Signal(str)
    ignore_trade = Signal(str)

    _trade_obj: Trade

    def __init__(self, trade_obj: Trade, parent: QWidget | None = None):
        super().__init__(parent)
        self._trade_obj = trade_obj
        self.trade_id = trade_obj.trade_id

        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setFrameShadow(QFrame.Shadow.Plain)
        self.setLineWidth(0)

        self.chaos_icon = QPixmap("assets/icons/chaos.png")
        self.divine_icon = QPixmap("assets/icons/divine.png")
        self.exalted_icon = QPixmap("assets/icons/exalted.png")

        self.init_ui()

    @property
    def trade_data(self) -> Trade:
        return self._trade_obj

    def get_currency_icon(self, currency_name: str, size: int = 20) -> QPixmap:
        icon = QPixmap()
        if currency_name.lower() == "chaos":
            icon = self.chaos_icon
        elif currency_name.lower() == "divine":
            icon = self.divine_icon
        elif currency_name.lower() == "exalted":
            icon = self.exalted_icon
        if icon.isNull():
            print(f"Warning: Icon not found for currency: {currency_name}")
            return QPixmap()
        return icon.scaled(
            size,
            size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(5)

        trade_obj = self._trade_obj

        top_row_layout = QHBoxLayout()
        self.item_name_label = QLabel(
            f"<b style='font-size: 16px; color: #EEEEEE;'>{trade_obj.item_name}</b>"
        )
        self.item_name_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )

        price_and_currency_widget = QWidget()

        price_currency_layout = QHBoxLayout()
        price_currency_layout.setContentsMargins(0, 0, 0, 0)
        price_currency_layout.setSpacing(2)

        self.price_label = QLabel(
            f"<b style='font-size: 18px; color: #F0A30A;'>{trade_obj.price}</b>"
        )
        self.price_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )

        currency_icon_label = QLabel()
        icon_pixmap = self.get_currency_icon(trade_obj.currency, size=24)
        currency_icon_label.setPixmap(icon_pixmap)
        currency_icon_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )

        price_currency_layout.addWidget(self.price_label)
        price_currency_layout.addWidget(currency_icon_label)
        price_currency_layout.addStretch(1)

        price_and_currency_widget.setLayout(price_currency_layout)

        top_row_layout.addWidget(self.item_name_label)
        top_row_layout.addWidget(price_and_currency_widget)
        main_layout.addLayout(top_row_layout)

        middle_row_layout = QHBoxLayout()
        self.buyer_name_label = QLabel(f"{trade_obj.buyer_name}")
        self.stash_tab_label = QLabel(
            f"<i style='color: #AAAAAA;'>{trade_obj.stash_tab}</i>"
        )
        self.stash_tab_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )

        middle_row_layout.addWidget(self.buyer_name_label)
        middle_row_layout.addWidget(self.stash_tab_label)
        main_layout.addLayout(middle_row_layout)

        status_timestamp_layout = QHBoxLayout()
        self.status_label = QLabel(
            f"Status: <b style='color: #66CCFF;'>{trade_obj.status.value}</b>"
        )

        elapsed_seconds = int((datetime.now() - trade_obj.start_time).total_seconds())
        minutes = elapsed_seconds // 60
        seconds = elapsed_seconds % 60
        initial_time_str = f"{minutes}m {seconds}s" if minutes > 0 else f"{seconds}s"

        self.timestamp_label = QLabel(f"<b>{initial_time_str}</b>")
        self.timestamp_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )

        status_timestamp_layout.addWidget(self.status_label)
        status_timestamp_layout.addStretch(1)
        status_timestamp_layout.addWidget(self.timestamp_label)
        main_layout.addLayout(status_timestamp_layout)

        main_layout.addSpacing(5)

        button_layout = QHBoxLayout()
        self.hold_button = QPushButton("Hold")
        self.invite_button = QPushButton("Invite")
        self.initiate_button = QPushButton("Trade")
        self.ignore_button = QPushButton("Ignore")

        button_layout.addWidget(self.hold_button)
        button_layout.addWidget(self.invite_button)
        button_layout.addStretch(1)
        button_layout.addWidget(self.initiate_button)
        button_layout.addWidget(self.ignore_button)

        main_layout.addLayout(button_layout)

        _ = self.hold_button.clicked.connect(
            lambda: self.hold_trade.emit(self.trade_id)
        )
        _ = self.invite_button.clicked.connect(
            lambda: self.invite_trade.emit(self.trade_id)
        )
        _ = self.initiate_button.clicked.connect(
            lambda: self.initiate_trade.emit(self.trade_id)
        )
        _ = self.ignore_button.clicked.connect(
            lambda: self.ignore_trade.emit(self.trade_id)
        )

    def _get_status_color(self, status: TradeStatus) -> str:
        """Helper to get color based on TradeStatus."""
        if status == TradeStatus.WAITING_FOR_INVITE:
            return "#66CCFF"
        elif status == TradeStatus.INVITE_SENT:
            return "#FFCC00"
        elif status == TradeStatus.JOINED_AREA:
            return "#66FF66"
        elif status == TradeStatus.TRADE_INITIATED:
            return "#FFAA00"
        elif status == TradeStatus.TRADE_ACCEPTED or status == TradeStatus.COMPLETED:
            return "#00FF00"
        elif status == TradeStatus.ON_HOLD:
            return "#FFCC00"
        elif status == TradeStatus.CANCELLED:
            return "#FF3333"

    def update_status(self, new_status: TradeStatus):
        self._trade_obj.status = new_status
        self.status_label.setText(
            f"Status: <b style='color: {self._get_status_color(new_status)};'>{new_status.value}</b>"
        )
        self._update_button_states()

    def _update_button_states(self):
        current_status = self._trade_obj.status

        self.invite_button.setEnabled(False)
        self.initiate_button.setEnabled(False)
        self.hold_button.setEnabled(True)
        self.ignore_button.setEnabled(True)

        if current_status == TradeStatus.WAITING_FOR_INVITE:
            self.invite_button.setEnabled(True)
            self.initiate_button.setEnabled(False)
            self.invite_button.setText("Invite")
            self.initiate_button.setText("Trade")

        elif current_status == TradeStatus.INVITE_SENT:
            self.invite_button.setEnabled(False)
            self.invite_button.setText("Invited")
            self.initiate_button.setEnabled(False)

        elif current_status == TradeStatus.JOINED_AREA:
            self.invite_button.setEnabled(False)
            self.invite_button.setText("Joined")
            self.initiate_button.setEnabled(True)

        elif current_status == TradeStatus.TRADE_INITIATED:
            self.invite_button.setEnabled(False)
            self.initiate_button.setEnabled(False)
            self.initiate_button.setText("Trading...")

        elif current_status in [TradeStatus.TRADE_ACCEPTED, TradeStatus.COMPLETED]:
            self.invite_button.setEnabled(False)
            self.initiate_button.setEnabled(False)
            self.hold_button.setEnabled(False)
            self.ignore_button.setEnabled(True)
            self.initiate_button.setText("Done")

        elif current_status == TradeStatus.ON_HOLD:
            self.invite_button.setEnabled(True)
            self.initiate_button.setEnabled(False)
            self.invite_button.setText("Invite (On Hold)")
            self.hold_button.setText("Unhold")

    def update_elapsed_time(self, elapsed_seconds: int):
        minutes = elapsed_seconds // 60
        seconds = elapsed_seconds % 60
        if minutes > 0:
            time_str = f"{minutes}m {seconds}s"
        else:
            time_str = f"{seconds}s"
        self.timestamp_label.setText(f"<b>{time_str}</b>")

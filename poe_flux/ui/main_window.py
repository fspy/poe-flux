import datetime
import re
from typing import override

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import QLabel, QMainWindow, QStatusBar, QVBoxLayout, QWidget

from poe_flux.config.app_config import AppConfig
from poe_flux.core.log_reader import PoELogReader
from poe_flux.data.enums import LogEventType, TradeStatus
from poe_flux.data.models import LogEvent, Trade
from poe_flux.log_parser.parser import PLAYER_JOINED_AREA_PATTERN
from poe_flux.ui.trade_list_widget import TradeListWidget
from poe_flux.utils.resource_utils import get_resource_path


class MainWindow(QMainWindow):
    def __init__(self, app_config: AppConfig):
        super().__init__()
        self.app_config = app_config

        self.setWindowTitle("PoE Flux")
        self.setGeometry(100, 100, 510, 665)
        self.setMinimumSize(510, 665)
        self.setMaximumSize(510, 1200)

        styles_file_path = get_resource_path("assets/styles/theme.qss")
        try:
            with open(styles_file_path, "r") as f:
                self.setStyleSheet(f.read())
        except FileNotFoundError:
            print("[Warning] Theme stylesheet not found. Using default styles.")

        central_widget = QWidget()
        central_widget.setObjectName("centralWidget")
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Initializing...", 3000)

        self.waiting_label = QLabel("Waiting for trades...")
        self.waiting_label.setObjectName("waitingLabel")
        self.waiting_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.waiting_label)

        self.trades_list_widget = TradeListWidget(self)
        main_layout.addWidget(self.trades_list_widget)

        self.waiting_label.show()
        self.trades_list_widget.hide()

        _ = self.trades_list_widget.trades_updated.connect(
            self._update_waiting_message_visibility
        )
        _ = self.trades_list_widget.status_message.connect(self.update_status_bar)

        self.log_reader = PoELogReader(self.app_config, self._get_active_buyers, self)

        _ = self.log_reader.trade_found.connect(self.trades_list_widget.add_trade)
        _ = self.log_reader.log_event_detected.connect(self.handle_general_log_event)
        _ = self.log_reader.status_message.connect(self.update_status_bar)

        self.log_reader.start_monitoring()

        self.elapsed_timer = QTimer(self)
        self.elapsed_timer.setInterval(1000)
        _ = self.elapsed_timer.timeout.connect(self.update_all_elapsed_times)
        self.elapsed_timer.start()

    def _get_active_buyers(self) -> set[str]:
        return {
            trade.buyer_name
            for trade in self.trades_list_widget.trades.values()
            if trade.status not in {TradeStatus.COMPLETED, TradeStatus.CANCELLED}
        }

    def handle_new_trade(self, trade_obj: Trade):
        self.trades_list_widget.add_trade(trade_obj)
        self.status_bar.showMessage(
            f"New trade found: {trade_obj.item_name} for {trade_obj.price} {trade_obj.currency}",
            5000,
        )

    def handle_general_log_event(self, log_event: LogEvent):
        if log_event.event_type == LogEventType.PLAYER_JOINED_AREA:
            match = re.search(PLAYER_JOINED_AREA_PATTERN, log_event.raw_line)
            if match:
                player_name = match.group("player_name").strip()
                for trade_id, trade in self.trades_list_widget.trades.items():
                    if (
                        trade.buyer_name == player_name
                        and trade.status == TradeStatus.INVITE_SENT
                    ):
                        self.trades_list_widget.update_trade_status(
                            trade_id, TradeStatus.JOINED_AREA
                        )
                        self.status_bar.showMessage(
                            f"{player_name} joined the area, ready to trade for invite.",
                            5000,
                        )
                        break
        elif log_event.event_type == LogEventType.TRADE_ACCEPTED:
            target_trade_id = None
            latest_timestamp = datetime.datetime.min
            for trade_id, trade in self.trades_list_widget.trades.items():
                if (
                    trade.status
                    in {TradeStatus.TRADE_INITIATED, TradeStatus.JOINED_AREA}
                    and trade.start_time > latest_timestamp
                ):
                    target_trade_id = trade_id
                    latest_timestamp = trade.start_time

            if target_trade_id:
                self.trades_list_widget.update_trade_status(
                    target_trade_id, TradeStatus.TRADE_ACCEPTED
                )
                self.status_bar.showMessage("Trade accepted!", 5000)
                QTimer.singleShot(
                    5000, lambda: self.trades_list_widget.remove_trade(target_trade_id)
                )
            else:
                self.status_bar.showMessage(
                    "Trade accepted log detected, but no matching active trade found.",
                    5000,
                )

    def update_status_bar(self, message: str):
        self.status_bar.showMessage(message, 3000)

    def update_all_elapsed_times(self):
        current_time = datetime.datetime.now()
        for trade_widget in self.trades_list_widget.trade_widgets.values():
            trade_obj = trade_widget.trade_data
            elapsed_seconds = int((current_time - trade_obj.start_time).total_seconds())
            trade_widget.update_elapsed_time(elapsed_seconds)

    def _update_waiting_message_visibility(self):
        if not self.trades_list_widget.trade_widgets:
            self.waiting_label.show()
            self.trades_list_widget.hide()
        else:
            self.waiting_label.hide()
            self.trades_list_widget.show()

    @override
    def closeEvent(self, event: QCloseEvent):
        self.log_reader.stop_monitoring()
        event.accept()

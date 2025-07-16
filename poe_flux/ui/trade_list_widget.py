from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QScrollArea, QVBoxLayout, QWidget

from poe_flux.data.enums import TradeStatus
from poe_flux.data.models import Trade
from poe_flux.ui.trade_widget import TradeWidget


class TradeListWidget(QWidget):
    trades_updated = Signal()

    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.trades: dict[str, Trade] = {}
        self.trade_widgets: dict[str, TradeWidget] = {}

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)

        self.scroll_area_content = QWidget()
        self.scroll_area_layout = QVBoxLayout(self.scroll_area_content)
        self.scroll_area_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.scroll_area.setWidget(self.scroll_area_content)
        self.main_layout.addWidget(self.scroll_area)

    def add_trade(self, trade_obj: Trade):
        trade_widget = TradeWidget(trade_obj)

        if trade_obj.trade_id in self.trades:
            print(f"Trade with ID {trade_obj.trade_id} already exists. Skipping.")
            return

        trade_widget = TradeWidget(trade_obj)

        self.trades[trade_obj.trade_id] = trade_obj
        self.trade_widgets[trade_obj.trade_id] = trade_widget

        _ = trade_widget.hold_trade.connect(self.handle_hold_trade)
        _ = trade_widget.invite_trade.connect(self.handle_invite_trade)
        _ = trade_widget.initiate_trade.connect(self.handle_initiate_trade)
        _ = trade_widget.ignore_trade.connect(self.handle_ignore_trade)

        self.scroll_area_layout.addWidget(trade_widget)
        self.trades_updated.emit()

    def remove_trade(self, trade_id: str):
        if trade_id in self.trades:
            del self.trades[trade_id]

            if trade_id in self.trade_widgets:
                trade_widget = self.trade_widgets.pop(trade_id)
                self.scroll_area_layout.removeWidget(trade_widget)
                trade_widget.deleteLater()
                print(f"Removed trade: {trade_id}")
                self.trades_updated.emit()
            else:
                print(f"Trade widget for {trade_id} not found in layout.")
        else:
            print(f"Trade with ID {trade_id} does not exist. Cannot remove.")

    def update_trade_status(self, trade_id: str, new_status: TradeStatus):
        if trade_id in self.trades:
            trade_obj = self.trades[trade_id]
            trade_obj.status = new_status

            if trade_id in self.trade_widgets:
                trade_widget = self.trade_widgets[trade_id]
                trade_widget.update_status(new_status)  # Pass enum to TradeWidget
                print(f"Updated status for trade {trade_id} to: {new_status.value}")
            else:
                print(
                    f"Warning: Widget for trade ID {trade_id} not found when updating status."
                )
        else:
            print(f"Trade with ID {trade_id} not found for status update.")

    def get_trade_obj(self, trade_id: str) -> Trade | None:
        return self.trades.get(trade_id)

    def handle_hold_trade(self, trade_id: str):
        trade = self.get_trade_obj(trade_id)
        if trade:
            if trade.status == TradeStatus.ON_HOLD:
                print(f"Unholding trade: {trade_id}")
                self.update_trade_status(trade_id, TradeStatus.WAITING_FOR_INVITE)
            else:
                print(f"Holding trade: {trade_id}")
                self.update_trade_status(trade_id, TradeStatus.ON_HOLD)

    def handle_invite_trade(self, trade_id: str):
        print(f"Inviting trade: {trade_id}")
        trade = self.get_trade_obj(trade_id)
        if trade:
            print(f"Simulating command: /invite {trade.buyer_name}")
            self.update_trade_status(trade_id, TradeStatus.INVITE_SENT)

    def handle_initiate_trade(self, trade_id: str):
        print(f"Initiating trade: {trade_id}")
        trade = self.get_trade_obj(trade_id)
        if trade:
            print(f"Simulating command: /tradewith {trade.buyer_name}")
            self.update_trade_status(trade_id, TradeStatus.TRADE_INITIATED)

    def handle_ignore_trade(self, trade_id: str):
        print(f"Ignoring trade: {trade_id}")
        self.remove_trade(trade_id)

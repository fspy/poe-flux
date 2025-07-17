from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import QScrollArea, QVBoxLayout, QWidget

from poe_flux.core.command_sender import CommandSender
from poe_flux.data.enums import TradeStatus
from poe_flux.data.models import Trade
from poe_flux.ui.trade_widget import TradeWidget


class TradeListWidget(QWidget):
    trades_updated = Signal()
    status_message = Signal(str, int)

    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.trade_objects: dict[str, Trade] = {}
        self.trade_widgets: dict[str, TradeWidget] = {}

        self.command_sender = CommandSender()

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
        if trade_obj.trade_id in self.trade_widgets:
            return

        trade_widget = TradeWidget(trade_obj)

        _ = trade_widget.hold_trade.connect(self.handle_hold_trade)
        _ = trade_widget.invite_trade.connect(self.handle_invite_trade)
        _ = trade_widget.initiate_trade.connect(self.handle_initiate_trade)
        _ = trade_widget.dismiss_trade.connect(self.handle_dismiss_trade)
        _ = trade_widget.finalize_trade.connect(self.handle_finalize_trade)

        self.scroll_area_layout.addWidget(trade_widget)
        self.trade_widgets[trade_obj.trade_id] = trade_widget
        self.trade_objects[trade_obj.trade_id] = trade_obj
        self.trades_updated.emit()
        self.status_message.emit(f"New trade from {trade_obj.buyer_name} for {trade_obj.item_name}", 3000)

    def remove_trade(self, trade_id: str):
        if trade_id in self.trade_widgets:
            widget = self.trade_widgets.pop(trade_id)
            _ = self.trade_objects.pop(trade_id, None)

            widget.setParent(None)
            widget.deleteLater()

            self.trades_updated.emit()
            self.status_message.emit("Trade completed/dismissed.", 3000)

    def update_trade_status(self, trade_id: str, new_status: TradeStatus):
        if trade_id in self.trade_widgets:
            trade_obj = self.trade_objects[trade_id]
            if trade_obj.status != new_status:
                trade_obj.status = new_status
                self.trade_widgets[trade_id].update_status(new_status)

    def get_trade_obj(self, trade_id: str) -> Trade | None:
        return self.trade_objects.get(trade_id)

    def handle_hold_trade(self, trade_id: str):
        trade = self.get_trade_obj(trade_id)
        if trade:
            if trade.status != TradeStatus.ON_HOLD:
                command = f"@{trade.buyer_name} hi, one minute please"
                if self.command_sender.send_command(command):
                    self.update_trade_status(trade_id, TradeStatus.ON_HOLD)
                    self.status_message.emit(f"Trade with {trade.buyer_name} is on hold.", 3000)
                else:
                    self.status_message.emit(f"Failed to message {trade.buyer_name}", 3000)
            else:
                # command = f"@{trade.buyer_name} ok, ready"
                # if self.command_sender.send_command(command):
                #     pass
                self.update_trade_status(trade_id, TradeStatus.WAITING_FOR_INVITE)
                self.status_message.emit(f"Trade with {trade.buyer_name} is no longer on hold.", 3000)

    def handle_invite_trade(self, trade_id: str):
        trade = self.get_trade_obj(trade_id)
        if trade:
            command = f"/invite {trade.buyer_name}"
            if self.command_sender.send_command(command):
                self.update_trade_status(trade_id, TradeStatus.INVITE_SENT)
                self.status_message.emit(f"Invite sent to {trade.buyer_name}", 3000)
            else:
                self.status_message.emit(f"Failed to send invite to {trade.buyer_name}", 3000)

    def handle_initiate_trade(self, trade_id: str):
        trade = self.get_trade_obj(trade_id)
        if trade:
            command = f"/tradewith {trade.buyer_name}"
            if self.command_sender.send_command(command):
                self.update_trade_status(trade_id, TradeStatus.TRADE_INITIATED)
            else:
                self.status_message.emit(f"Failed to send trade command for {trade.buyer_name}", 3000)

    def handle_dismiss_trade(self, trade_id: str):
        trade = self.get_trade_obj(trade_id)
        if trade:
            self.remove_trade(trade_id)
            self.status_message.emit(f"Trade with {trade.buyer_name} dismissed.", 3000)

    def handle_finalize_trade(self, trade_id: str):
        trade = self.get_trade_obj(trade_id)
        if trade:
            kick_command = f"/kick {trade.buyer_name}"
            thanks_message = f"@{trade.buyer_name} ty"
            if self.command_sender.send_command(kick_command):
                QTimer.singleShot(200, lambda: self.command_sender.send_command(thanks_message))

                self.status_message.emit(f"Trade with {trade.buyer_name} completed.", 3000)
                self.update_trade_status(trade_id, TradeStatus.COMPLETED)
                QTimer.singleShot(1000, lambda: self.remove_trade(trade_id))
            else:
                self.status_message.emit(f"Failed to send kick command for {trade.buyer_name}", 3000)

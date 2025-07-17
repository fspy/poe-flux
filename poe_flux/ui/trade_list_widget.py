import subprocess
import time
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QScrollArea, QVBoxLayout, QWidget

from poe_flux.data.enums import TradeStatus
from poe_flux.data.models import Trade
from poe_flux.ui.trade_widget import TradeWidget


class TradeListWidget(QWidget):
    trades_updated = Signal()
    status_message = Signal(str, int)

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
        _ = trade_widget.complete_trade.connect(self.handle_complete_trade)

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
                trade_widget.update_status(new_status)
                print(f"Updated status for trade {trade_id} to: {new_status.value}")
            else:
                print(
                    f"Warning: Widget for trade ID {trade_id} not found when updating status."
                )
        else:
            print(f"Trade with ID {trade_id} not found for status update.")

    def get_trade_obj(self, trade_id: str) -> Trade | None:
        return self.trades.get(trade_id)

    def _send_command_to_poe(self, command: str):
        poe_window_class = "steam_app_238960"
        try:
            window_id_result = subprocess.run(
                ["xdotool", "search", "--class", poe_window_class],
                capture_output=True,
                text=True,
                check=False,
            )

            window_id = (
                window_id_result.stdout.strip().splitlines()[-1]
                if window_id_result.stdout.strip()
                else None
            )

            if not window_id:
                window_id_result = subprocess.run(
                    ["xdotool", "search", "--name", "Path of Exile"],
                    capture_output=True,
                    text=True,
                    check=False,
                )

                window_id = (
                    window_id_result.stdout.strip().splitlines()[-1]
                    if window_id_result.stdout.strip()
                    else None
                )

            if not window_id:
                self.status_message.emit("PoE window not found.", 5000)
                print("No Path of Exile window found.")
                return False

            _ = subprocess.run(["xdotool", "windowactivate", window_id], check=True)
            time.sleep(0.3)

            _ = subprocess.run(
                ["xdotool", "key", "--window", window_id, "Return"], check=True
            )
            time.sleep(0.02)

            _ = subprocess.run(
                [
                    "xdotool",
                    "type",
                    "--clearmodifiers",
                    "--delay",
                    "2",
                    command,
                ],
                check=True,
            )
            time.sleep(0.02)

            _ = subprocess.run(
                ["xdotool", "key", "--window", window_id, "Return"], check=True
            )

            self.status_message.emit(
                f"Command '{command}' sent to PoE via xdotool.", 3000
            )
            return True

        except subprocess.CalledProcessError as e:
            self.status_message.emit(
                f"xdotool error: {e}. Is xdotool installed correctly?", 5000
            )
            print(f"Error with xdotool: {e}. Command: {e.cmd}, Output: {e.stderr}")
            return False
        except FileNotFoundError:
            self.status_message.emit("xdotool not found. Please install it.", 5000)
            print(
                "Error: xdotool not found. Please install it (`sudo apt install xdotool` or equivalent)."
            )
            return False
        except Exception as e:
            self.status_message.emit(
                f"An unexpected error occurred with xdotool: {e}", 5000
            )
            print(f"An unexpected error occurred with xdotool: {e}")
            return False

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
        trade = self.get_trade_obj(trade_id)
        if trade:
            command = f"/invite {trade.buyer_name}"
            if self._send_command_to_poe(command):
                self.update_trade_status(trade_id, TradeStatus.INVITE_SENT)
            else:
                self.status_message.emit(
                    f"Failed to send invite command for {trade.buyer_name}", 5000
                )

    def handle_initiate_trade(self, trade_id: str):
        trade = self.get_trade_obj(trade_id)
        if trade:
            command = f"/tradewith {trade.buyer_name}"
            if self._send_command_to_poe(command):
                self.update_trade_status(trade_id, TradeStatus.TRADE_INITIATED)
            else:
                self.status_message.emit(
                    f"Failed to send trade command for {trade.buyer_name}", 5000
                )

    def handle_complete_trade(self, trade_id: str):
        trade = self.get_trade_obj(trade_id)
        if trade:
            command = f"/kick {trade.buyer_name}"
            if self._send_command_to_poe(command):
                self.update_trade_status(trade_id, TradeStatus.COMPLETED)
                self.remove_trade(trade_id)
            else:
                self.status_message.emit(
                    f"Failed to send kick command for {trade.buyer_name}", 5000
                )

    def handle_ignore_trade(self, trade_id: str):
        print(f"Ignoring trade: {trade_id}")
        self.remove_trade(trade_id)

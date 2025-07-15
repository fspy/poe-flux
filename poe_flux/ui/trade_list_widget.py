import uuid

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QScrollArea, QVBoxLayout, QWidget

from .trade_widget import TradeWidget


# --- TradeListWidget Implementation ---
class TradeListWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.trades = {}  # Store TradeWidget instances by their ID

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setAlignment(Qt.AlignTop)  # Align widgets to the top

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area_content = QWidget()
        self.scroll_area_layout = QVBoxLayout(self.scroll_area_content)
        self.scroll_area_layout.setAlignment(Qt.AlignTop)  # Align content to the top

        self.scroll_area.setWidget(self.scroll_area_content)
        self.main_layout.addWidget(self.scroll_area)

    def add_trade(self, trade_data):
        if "id" not in trade_data or not trade_data["id"]:
            trade_data["id"] = str(uuid.uuid4())

        # Store the full trade_data dictionary along with the widget
        self.trades[trade_data["id"]] = {
            "widget": TradeWidget(trade_data),
            "data": trade_data,  # Store the raw data
        }

        trade_widget = self.trades[trade_data["id"]]["widget"]
        trade_widget.hold_trade.connect(self.handle_hold_trade)
        trade_widget.initiate_trade.connect(self.handle_initiate_trade)
        trade_widget.ignore_trade.connect(self.handle_ignore_trade)

        self.scroll_area_layout.addWidget(trade_widget)

    def remove_trade(self, trade_id):
        if trade_id in self.trades:
            trade_info = self.trades.pop(trade_id)
            trade_widget = trade_info["widget"]
            self.scroll_area_layout.removeWidget(trade_widget)
            trade_widget.deleteLater()

    def update_trade_status(self, trade_id, new_status):
        if trade_id in self.trades:
            self.trades[trade_id]["widget"].update_status(new_status)
            self.trades[trade_id]["data"]["status"] = (
                new_status  # Update stored data as well
            )

    def get_trade_data(self, trade_id):
        """Helper to retrieve the raw trade data for a given ID."""
        return self.trades.get(trade_id, {}).get("data")

    def handle_hold_trade(self, trade_id):
        print(f"Holding trade: {trade_id}")
        self.update_trade_status(trade_id, "On Hold")
        # Implement your game-specific logic here

    def handle_initiate_trade(self, trade_id):
        print(f"Initiating trade: {trade_id}")
        self.update_trade_status(trade_id, "Ready to trade")
        # Implement your game-specific logic here (e.g., send invite)

    def handle_ignore_trade(self, trade_id):
        print(f"Ignoring trade: {trade_id}")
        self.remove_trade(trade_id)
        # Implement your game-specific logic here

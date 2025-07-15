import datetime
import random
import uuid

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QMainWindow, QPushButton, QVBoxLayout, QWidget

from .trade_list_widget import TradeListWidget


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Game Trade Manager")
        self.setGeometry(100, 100, 800, 600)

        self.setStyleSheet("background-color: #111;")

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)

        self.trade_list_widget = TradeListWidget()
        self.main_layout.addWidget(self.trade_list_widget)

        # Example buttons for adding/simulating trades
        self.add_trade_button = QPushButton("Add New Trade (Simulated)")
        self.add_trade_button.clicked.connect(self.simulate_new_trade)
        self.main_layout.addWidget(self.add_trade_button)

        self.status_update_button = QPushButton("Simulate Status Update")
        self.status_update_button.clicked.connect(self.simulate_status_update)
        self.main_layout.addWidget(self.status_update_button)

        # Simulate some initial trades
        self.simulate_initial_trades()

        # Timer for elapsed time updates
        self.elapsed_timer = QTimer(self)
        self.elapsed_timer.setInterval(1000)  # Update every second
        self.elapsed_timer.timeout.connect(self.update_all_elapsed_times)
        self.elapsed_timer.start()

    def simulate_new_trade(self):
        item_names = [
            "Exalted Orb",
            "Chaos Orb",
            "Divine Orb",
            "Mirror of Kalandra",
            "Orb of Alchemy",
        ]
        currencies = ["Chaos Orb", "Exalted Orb"]
        buyer_names = ["PlayerX", "GamerY", "NoobZ", "ProTrader"]
        stash_tabs = ["~price 10c", "~b/o 1ex", "Quad Tab", "Currency Tab"]

        trade_data = {
            "id": str(uuid.uuid4()),
            "price": random.randint(1, 100),
            "currency": random.choice(currencies),
            "itemName": random.choice(item_names),
            "buyerName": random.choice(buyer_names),
            "stashTab": random.choice(stash_tabs),
            "start_time": datetime.datetime.now(),  # Store datetime object
            "status": "Waiting for invite",
        }
        self.trade_list_widget.add_trade(trade_data)

    def simulate_initial_trades(self):
        initial_trades = [
            {
                "id": "trade_001",
                "price": 10,
                "currency": "Chaos Orb",
                "itemName": "Exalted Orb",
                "buyerName": "Alice",
                "stashTab": "Currency Tab",
                "start_time": datetime.datetime.now()
                - datetime.timedelta(seconds=random.randint(10, 300)),
                "status": "Waiting for invite",
            },
            {
                "id": "trade_002",
                "price": 2,
                "currency": "Exalted Orb",
                "itemName": "Mirror of Kalandra",
                "buyerName": "Bob",
                "stashTab": "Premium 1",
                "start_time": datetime.datetime.now()
                - datetime.timedelta(seconds=random.randint(10, 300)),
                "status": "Ready to trade",
            },
            {
                "id": "trade_003",
                "price": 50,
                "currency": "Chaos Orb",
                "itemName": "Divine Orb",
                "buyerName": "Charlie",
                "stashTab": "~price 50c",
                "start_time": datetime.datetime.now()
                - datetime.timedelta(seconds=random.randint(10, 300)),
                "status": "Trade accepted",
            },
        ]
        for trade in initial_trades:
            self.trade_list_widget.add_trade(trade)

    def simulate_status_update(self):
        if not self.trade_list_widget.trades:
            print("No trades to update.")
            return

        trade_id = random.choice(list(self.trade_list_widget.trades.keys()))
        statuses = ["Waiting for invite", "Ready to trade", "Trade accepted", "On Hold"]
        new_status = random.choice(statuses)
        self.trade_list_widget.update_trade_status(trade_id, new_status)
        print(f"Simulated update for {trade_id}: {new_status}")

    def update_all_elapsed_times(self):
        current_time = datetime.datetime.now()
        for trade_id, trade_info in self.trade_list_widget.trades.items():
            # Access the TradeWidget instance from the 'widget' key
            trade_widget = trade_info["widget"]
            trade_data = trade_info["data"]  # Get the associated data

            if "start_time" in trade_data and isinstance(
                trade_data["start_time"], datetime.datetime
            ):
                elapsed_seconds = int(
                    (current_time - trade_data["start_time"]).total_seconds()
                )
                trade_widget.update_elapsed_time(elapsed_seconds)

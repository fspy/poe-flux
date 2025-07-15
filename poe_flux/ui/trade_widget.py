from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout


class TradeWidget(QFrame):
    hold_trade = Signal(str)
    initiate_trade = Signal(str)
    ignore_trade = Signal(str)

    def __init__(self, trade_data, parent=None):
        super().__init__(parent)
        self.trade_id = trade_data.get("id")  # Unique ID for the trade
        self.setFrameShape(QFrame.StyledPanel)
        self.setFrameShadow(QFrame.Raised)
        self.setLineWidth(1)
        # Dark theme styling: dark background, lighter text
        self.setStyleSheet("""
            QFrame {
                background-color: #222222; /* Dark background */
                border: 1px solid #444444; /* Darker border */
                border-radius: 5px;
                padding: 5px;
                margin: 2px;
            }
            QLabel {
                color: #DDDDDD; /* Light gray text */
            }
            QPushButton {
                background-color: #444444;
                color: #EEEEEE;
                border: 1px solid #666666;
                border-radius: 3px;
                padding: 3px 8px;
            }
            QPushButton:hover {
                background-color: #555555;
            }
        """)

        # Load currency icons (Make sure these paths are correct!)
        self.chaos_icon = QPixmap("chaos.png")  #
        self.divine_icon = QPixmap("divine.png")  #
        self.exalted_icon = QPixmap("exalted.png")  # Placeholder for Exalted Orb icon

        self.init_ui(trade_data)

    def get_currency_icon(self, currency_name, size=20):
        icon = QPixmap()
        if currency_name.lower() == "chaos orb":
            icon = self.chaos_icon
        elif currency_name.lower() == "divine orb":
            icon = self.divine_icon
        elif currency_name.lower() == "exalted orb":
            icon = self.exalted_icon
        return icon.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)

    def init_ui(self, trade_data):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)  # Add some padding

        # --- Top Row: Item Name & Price/Currency ---
        top_row_layout = QHBoxLayout()
        self.item_name_label = QLabel(
            f"<b style='font-size: 16px; color: #EEEEEE;'>{trade_data.get('itemName', 'N/A')}</b>"
        )
        self.item_name_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        # Merged Price and Currency with Icon
        price_currency_layout = QHBoxLayout()
        price = trade_data.get("price", "N/A")
        currency = trade_data.get("currency", "N/A")

        self.price_label = QLabel(
            f"<b style='font-size: 18px; color: #F0A30A;'>{price}</b>"
        )  # Make price stand out
        self.price_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        currency_icon_label = QLabel()
        icon_pixmap = self.get_currency_icon(currency, size=24)  # Slightly larger icon
        currency_icon_label.setPixmap(icon_pixmap)
        currency_icon_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        price_currency_layout.addWidget(self.price_label)
        price_currency_layout.addWidget(currency_icon_label)
        price_currency_layout.setSpacing(2)  # Minimal spacing between price and icon
        price_currency_layout.addStretch(1)  # Push to right

        top_row_layout.addWidget(self.item_name_label)
        top_row_layout.addLayout(price_currency_layout)
        main_layout.addLayout(top_row_layout)

        # --- Middle Row: Buyer Name & Stash Tab ---
        middle_row_layout = QHBoxLayout()
        self.buyer_name_label = QLabel(f"Buyer: {trade_data.get('buyerName', 'N/A')}")
        self.stash_tab_label = QLabel(
            f"<i style='color: #AAAAAA;'>{trade_data.get('stashTab', 'N/A')}</i>"
        )  # Italicize stash tab
        self.stash_tab_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        middle_row_layout.addWidget(self.buyer_name_label)
        middle_row_layout.addWidget(self.stash_tab_label)
        main_layout.addLayout(middle_row_layout)

        # --- Status and Timestamp (elapsed time) ---
        status_timestamp_layout = QHBoxLayout()
        self.status_label = QLabel(
            f"Status: <b style='color: #66CCFF;'>{trade_data.get('status', 'Waiting')}</b>"
        )  # Blue for status
        self.timestamp_label = QLabel(
            f"<b>{trade_data.get('timestamp', '0s')}</b>"
        )  # Bold elapsed time
        self.timestamp_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        status_timestamp_layout.addWidget(self.status_label)
        status_timestamp_layout.addStretch(1)  # Push timestamp to right
        status_timestamp_layout.addWidget(self.timestamp_label)
        main_layout.addLayout(status_timestamp_layout)

        main_layout.addSpacing(10)  # Add some space before buttons

        # --- Action Buttons ---
        button_layout = QHBoxLayout()
        self.hold_button = QPushButton("Hold")
        self.initiate_button = QPushButton("Initiate Trade")
        self.ignore_button = QPushButton("Ignore")

        button_layout.addWidget(self.hold_button)
        button_layout.addStretch(1)  # Push buttons to center/right slightly
        button_layout.addWidget(self.initiate_button)
        button_layout.addWidget(self.ignore_button)

        main_layout.addLayout(button_layout)

        # Connect buttons to signals
        self.hold_button.clicked.connect(lambda: self.hold_trade.emit(self.trade_id))
        self.initiate_button.clicked.connect(
            lambda: self.initiate_trade.emit(self.trade_id)
        )
        self.ignore_button.clicked.connect(
            lambda: self.ignore_trade.emit(self.trade_id)
        )

    def update_status(self, new_status):
        self.status_label.setText(
            f"Status: <b style='color: #66CCFF;'>{new_status}</b>"
        )
        # Change color based on status
        if new_status == "Trade accepted":
            self.status_label.setStyleSheet("color: #66FF66;")  # Green
        elif new_status == "On Hold":
            self.status_label.setStyleSheet("color: #FFCC00;")  # Yellow/Orange
        else:
            self.status_label.setStyleSheet("color: #66CCFF;")  # Blue

    def update_elapsed_time(self, elapsed_seconds):
        self.timestamp_label.setText(f"<b>{elapsed_seconds}s</b>")

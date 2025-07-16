from dataclasses import dataclass, field
from datetime import datetime

from .enums import LogEventType, TradeStatus


@dataclass
class LogEvent:
    event_type: LogEventType
    raw_line: str
    timestamp_raw: str
    start_time: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        pass


@dataclass
class TradeLogEvent(LogEvent):
    buyer_name: str = field(kw_only=True)
    item_name: str = field(kw_only=True)
    price: int = field(kw_only=True)
    currency: str = field(kw_only=True)
    stash_tab: str = field(kw_only=True)
    position: str = field(kw_only=True)

    def __post_init__(self):
        super().__post_init__()
        if not self.buyer_name:
            raise ValueError("Buyer name cannot be empty")
        if self.price < 0:
            raise ValueError("Price cannot be negative")


@dataclass
class Trade:
    trade_id: str
    timestamp_raw: str
    start_time: datetime
    buyer_name: str
    item_name: str
    price: int
    currency: str
    stash_tab: str
    position: str
    status: TradeStatus = TradeStatus.WAITING_FOR_INVITE

    def __post_init__(self):
        if self.price < 0:
            raise ValueError("Price cannot be negative")
        if not self.trade_id:
            raise ValueError("Trade ID cannot be empty")

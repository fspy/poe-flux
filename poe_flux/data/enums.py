from enum import Enum


class LogEventType(Enum):
    TRADE = "trade"
    PLAYER_JOINED_AREA = "player_joined_area"
    TRADE_ACCEPTED = "trade_accepted"
    REFLECTING_MIST = "reflecting_mist"
    NAMELESS_SEER = "nameless_seer"
    ORIGINATOR_MEMORY = "originator_memory"
    UNKNOWN = "unknown"


class TradeStatus(Enum):
    WAITING_FOR_INVITE = "Waiting for invite"
    INVITE_SENT = "Invite sent"
    JOINED_AREA = "Joined hideout"
    TRADE_INITIATED = "Trade initiated"
    TRADE_ACCEPTED = "Trade accepted"
    ON_HOLD = "On hold"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"

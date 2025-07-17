import re
from datetime import datetime

from poe_flux.data.enums import LogEventType
from poe_flux.data.models import LogEvent, TradeLogEvent

TRADE_MESSAGE_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2}).*?"
    + r"@From (?:<[^>]+>\s)?"
    + r"(?P<buyer_name>[^:]+?): Hi, I would like to buy your "
    + r"(?P<item_name>.+?) listed for (?P<price>\d+) (?P<currency>.+?) in .*?"
    + r"\(stash tab \"(?P<stash_tab>.+?)\"; position: (?P<position>.+?)\)$"
)
PLAYER_JOINED_AREA_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2}).*?\[INFO Client \d+\] : (?P<player_name>.+?) has joined the area\.$"
)
TRADE_ACCEPTED_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2}).*?\[INFO Client \d+\] : Trade accepted\.$"
)
REFLECTING_MIST_PATTERN = re.compile(r".*?: A Reflecting Mist has manifested nearby\.$")
NAMELESS_SEER_PATTERN = re.compile(r".*?: The Nameless Seer has appeared nearby\.$")
ORIGINATOR_MEMORY_PATTERN = re.compile(r".*?Eagon Caeserius: ")
TIMESTAMP_PREFIX_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2})"
)


def get_timestamp_from_line(line: str) -> datetime:
    match = TIMESTAMP_PREFIX_PATTERN.match(line)
    if match:
        ts_str = match.group("timestamp")
        return datetime.strptime(ts_str, "%Y/%m/%d %H:%M:%S")
    return datetime.now()


def parse_log_line(line: str) -> LogEvent:
    match = TRADE_MESSAGE_PATTERN.match(line)
    if match:
        extracted_data = match.groupdict()
        try:
            timestamp_raw = extracted_data["timestamp"]
            start_time = datetime.strptime(timestamp_raw, "%Y/%m/%d %H:%M:%S")
            return TradeLogEvent(
                event_type=LogEventType.TRADE,
                raw_line=line,
                timestamp_raw=extracted_data["timestamp"],
                start_time=start_time,
                buyer_name=extracted_data["buyer_name"].strip(),
                item_name=extracted_data["item_name"].strip(),
                price=int(extracted_data["price"]),
                currency=extracted_data["currency"].strip().lower(),
                stash_tab=extracted_data["stash_tab"].strip(),
                position=extracted_data["position"].strip(),
            )
        except (ValueError, KeyError) as e:
            print(f"Error parsing trade log line: {e}")
            return LogEvent(
                event_type=LogEventType.UNKNOWN,
                raw_line=line,
                timestamp_raw=get_timestamp_from_line(line).strftime(
                    "%Y/%m/%d %H:%M:%S"
                ),
                start_time=get_timestamp_from_line(line),
            )

    match = PLAYER_JOINED_AREA_PATTERN.search(line)
    if match:
        extracted_data = match.groupdict()
        timestamp_raw = extracted_data["timestamp"]
        start_time = datetime.strptime(timestamp_raw, "%Y/%m/%d %H:%M:%S")
        return LogEvent(
            event_type=LogEventType.PLAYER_JOINED_AREA,
            raw_line=line,
            timestamp_raw=timestamp_raw,
            start_time=start_time,
        )

    match = TRADE_ACCEPTED_PATTERN.search(line)
    if match:
        extracted_data = match.groupdict()
        timestamp_raw = extracted_data["timestamp"]
        start_time = datetime.strptime(timestamp_raw, "%Y/%m/%d %H:%M:%S")
        return LogEvent(
            event_type=LogEventType.TRADE_ACCEPTED,
            raw_line=line,
            timestamp_raw=timestamp_raw,
            start_time=start_time,
        )

    if REFLECTING_MIST_PATTERN.search(line):
        timestamp_raw_match = TIMESTAMP_PREFIX_PATTERN.match(line)
        timestamp_raw = (
            timestamp_raw_match.group("timestamp")
            if timestamp_raw_match
            else datetime.now().strftime("%Y/%m/%d %H:%M:%S")
        )
        start_time = datetime.strptime(timestamp_raw, "%Y/%m/%d %H:%M:%S")
        return LogEvent(
            event_type=LogEventType.REFLECTING_MIST,
            raw_line=line,
            timestamp_raw=timestamp_raw,
            start_time=start_time,
        )

    if NAMELESS_SEER_PATTERN.search(line):
        timestamp_raw_match = TIMESTAMP_PREFIX_PATTERN.match(line)
        timestamp_raw = (
            timestamp_raw_match.group("timestamp")
            if timestamp_raw_match
            else datetime.now().strftime("%Y/%m/%d %H:%M:%S")
        )
        start_time = datetime.strptime(timestamp_raw, "%Y/%m/%d %H:%M:%S")
        return LogEvent(
            event_type=LogEventType.NAMELESS_SEER,
            raw_line=line,
            timestamp_raw=timestamp_raw,
            start_time=start_time,
        )

    if ORIGINATOR_MEMORY_PATTERN.search(line):
        timestamp_raw_match = TIMESTAMP_PREFIX_PATTERN.match(line)
        timestamp_raw = (
            timestamp_raw_match.group("timestamp")
            if timestamp_raw_match
            else datetime.now().strftime("%Y/%m/%d %H:%M:%S")
        )
        start_time = datetime.strptime(timestamp_raw, "%Y/%m/%d %H:%M:%S")
        return LogEvent(
            event_type=LogEventType.ORIGINATOR_MEMORY,
            raw_line=line,
            timestamp_raw=timestamp_raw,
            start_time=start_time,
        )

    timestamp_raw_match = TIMESTAMP_PREFIX_PATTERN.match(line)
    timestamp_raw = (
        timestamp_raw_match.group("timestamp")
        if timestamp_raw_match
        else datetime.now().strftime("%Y/%m/%d %H:%M:%S")
    )

    return LogEvent(
        event_type=LogEventType.UNKNOWN,
        raw_line=line,
        timestamp_raw=timestamp_raw,
        start_time=datetime.strptime(timestamp_raw, "%Y/%m/%d %H:%M:%S"),
    )

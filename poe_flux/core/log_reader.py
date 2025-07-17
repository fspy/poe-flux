import os
import uuid
from typing import Callable

from PySide6.QtCore import QObject, QTimer, Signal

from poe_flux.config.app_config import AppConfig, SoundConfig
from poe_flux.data.enums import LogEventType, TradeStatus
from poe_flux.data.models import LogEvent, Trade, TradeLogEvent
from poe_flux.log_parser.parser import PLAYER_JOINED_AREA_PATTERN, parse_log_line
from poe_flux.utils.sound_player import SoundPlayer


class PoELogReader(QObject):
    trade_found = Signal(Trade)
    log_event_detected = Signal(LogEvent)
    status_message = Signal(str)

    def __init__(
        self,
        app_config: AppConfig,
        get_active_trade_buyers_func: Callable[[], set[str]],
        parent: QObject | None = None,
    ):
        super().__init__(parent)
        self.app_config = app_config
        self.log_file_path = app_config.paths.poe_log_file
        self.sound_settings: SoundConfig = app_config.sound

        self.file_handle = None
        self.last_position = 0
        self.is_running = False

        self._get_active_buyers = get_active_trade_buyers_func

        self.sound_player = SoundPlayer()

        self.timer = QTimer(self)
        self.timer.setInterval(200)
        _ = self.timer.timeout.connect(self._read_new_lines)

    def start_monitoring(self):
        if self.is_running:
            self.status_message.emit("Log reader is already running.")
            return

        if not self.log_file_path:
            self.status_message.emit("Log file path not set. Load config first.")
            return

        if not os.path.exists(self.log_file_path):
            self.status_message.emit(
                f"Error: Log file not found at '{self.log_file_path}'"
            )
            return

        try:
            self.file_handle = open(self.log_file_path, "rb")
            self.last_position = self.file_handle.seek(0, os.SEEK_END)

            self.is_running = True
            self.timer.start()
            self.status_message.emit(
                f"Started monitoring log file: '{self.log_file_path}'"
            )
        except IOError as e:
            self.status_message.emit(f"Failed to open log file: {e}")
            self.stop_monitoring()

    def stop_monitoring(self):
        if not self.is_running:
            self.status_message.emit("Log reader is not running.")
            return

        self.timer.stop()
        if self.file_handle:
            self.file_handle.close()
            self.file_handle = None
        self.is_running = False
        self.status_message.emit("Stopped monitoring log file.")

    def _read_new_lines(self):
        if not self.is_running or not self.file_handle:
            return

        current_position = self.file_handle.tell()
        end_position = self.file_handle.seek(0, os.SEEK_END)

        if end_position < self.last_position:
            self.status_message.emit(
                "Log file rotated or truncated. Re-seeking to end."
            )
            self.last_position = self.file_handle.seek(0)
        elif end_position == self.last_position:
            _ = self.file_handle.seek(current_position)
            return

        _ = self.file_handle.seek(self.last_position)

        new_lines = self.file_handle.readlines()
        for raw_line in new_lines:
            try:
                line = raw_line.decode("utf-8", errors="ignore").strip()
            except UnicodeDecodeError:
                print(f"Warning: Failed to decode line: {raw_line}")
                continue

            if not line:
                continue

            parsed_event = parse_log_line(line)

            if parsed_event.event_type == LogEventType.TRADE:
                if isinstance(parsed_event, TradeLogEvent):
                    trade_obj = Trade(
                        trade_id=str(uuid.uuid4()),
                        timestamp_raw=parsed_event.timestamp_raw,
                        start_time=parsed_event.start_time,
                        buyer_name=parsed_event.buyer_name,
                        item_name=parsed_event.item_name,
                        price=parsed_event.price,
                        currency=parsed_event.currency,
                        stash_tab=parsed_event.stash_tab,
                        position=parsed_event.position,
                        status=TradeStatus.WAITING_FOR_INVITE,
                    )
                    self.trade_found.emit(trade_obj)
                    self.status_message.emit(
                        f"Trade found: {trade_obj.buyer_name} wants {trade_obj.item_name} for {trade_obj.price} {trade_obj.currency} in {trade_obj.stash_tab}."
                    )

            elif parsed_event.event_type == LogEventType.PLAYER_JOINED_AREA:
                match = PLAYER_JOINED_AREA_PATTERN.search(parsed_event.raw_line)
                if match:
                    player_name = match.group("player_name").strip()
                    if player_name in self._get_active_buyers():
                        self.log_event_detected.emit(parsed_event)
                        self.status_message.emit(
                            f"Player '{player_name}' joined the area."
                        )
            elif parsed_event.event_type == LogEventType.TRADE_ACCEPTED:
                self.log_event_detected.emit(parsed_event)
                self.status_message.emit("Trade accepted event detected.")

            elif parsed_event.event_type == LogEventType.REFLECTING_MIST:
                if self.sound_settings.enable_reflecting_mist_sound:
                    sound_file = self.sound_settings.reflecting_mist_sound_file
                    self.sound_player.play_sound(sound_file)
                    self.status_message.emit("Played 'Reflecting Mist' sound.")

            elif parsed_event.event_type == LogEventType.NAMELESS_SEER:
                if self.sound_settings.enable_nameless_seer_sound:
                    sound_file = self.sound_settings.nameless_seer_sound_file
                    self.sound_player.play_sound(sound_file)
                    self.status_message.emit("Played 'Nameless Seer' sound.")

            elif parsed_event.event_type == LogEventType.ORIGINATOR_MEMORY:
                if self.sound_settings.enable_originator_memory_sound:
                    sound_file = self.sound_settings.originator_memory_sound_file
                    self.sound_player.play_sound(sound_file)
                    self.status_message.emit("Played 'Originator Memory' sound.")

        self.last_position = self.file_handle.tell()

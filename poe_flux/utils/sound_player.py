import os
from pathlib import Path
import threading
import subprocess


class SoundPlayer:
    def __init__(self):
        self._ffplay_available = self._check_ffplay_availability()
        if not self._ffplay_available:
            print("SoundPlayer Warning: ffplay not found. Audio playback may not work.")

    def _check_ffplay_availability(self):
        try:
            _ = subprocess.run(
                ["ffplay", "-version"],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False

    def play_sound(self, file_path: Path):
        if not os.path.exists(file_path):
            print(f"SoundPlayer Warning: Sound file not found: {file_path}")
            return

        if not self._ffplay_available:
            print(
                f"SoundPlayer Warning: ffplay is not available. Cannot play '{file_path}'"
            )

        def _play():
            try:
                command = [
                    "ffplay",
                    "-nodisp",
                    "-autoexit",
                    "-loglevel",
                    "quiet",
                    "-i",
                    str(file_path),
                ]
                _ = subprocess.run(command, check=True, timeout=3)
            except subprocess.TimeoutExpired:
                print(f"SoundPlayer Warning: Playback of {file_path} timed out.")
            except subprocess.CalledProcessError as e:
                print(
                    f"SoundPlayer Error: Could not play sound {file_path}: {e.stderr.strip() if e.stderr else e}"
                )
            except Exception as e:
                print(
                    f"SoundPlayer Error: An unexpected error occurred while playing {file_path}: {e}"
                )

        threading.Thread(target=_play, daemon=True).start()

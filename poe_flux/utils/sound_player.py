import os
from pathlib import Path
import threading
import subprocess
import sys


class SoundPlayer:
    def __init__(self):
        if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
            self._base_path = Path(sys._MEIPASS)
        else:
            self._base_path = Path(__file__).parent.parent.parent

        self._ffplay_path = self._find_ffplay_in_bundle()
        if not self._ffplay_path:
            print("SoundPlayer Warning: ffplay not found. Audio playback may not work.")
            self._ffplay_available = False
        else:
            self._ffplay_available = True

    def _find_ffplay_in_bundle(self) -> Path | None:
        bundled_ffplay = self._base_path / "ffplay"
        if sys.platform == "win32":
            bundled_ffplay = self._base_path / "ffplay.exe"

        if bundled_ffplay.is_file():
            print(f"DEBUG: Found ffplay in bundle: {bundled_ffplay}")
            return bundled_ffplay
        else:
            return self._check_ffplay_availability_in_path()

    def _check_ffplay_availability_in_path(self) -> Path | None:
        ffplay_exe = "ffplay.exe" if sys.platform == "win32" else "ffplay"
        try:
            import shutil

            ffplay_full_path = shutil.which(ffplay_exe)
            if ffplay_full_path:
                print(f"DEBUG: Found ffplay in system PATH: {ffplay_full_path}")
                return Path(ffplay_full_path)
            return None
        except Exception as e:
            print(f"DEBUG: Error checking ffplay in PATH: {e}")
            return None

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

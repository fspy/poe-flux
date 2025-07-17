import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path

from poe_flux.utils.resource_utils import get_resource_path


class SoundPlayer:
    def __init__(self):
        self._ffplay_path = self._find_ffplay_in_bundle()
        if not self._ffplay_path:
            print("SoundPlayer Warning: ffplay not found. Audio playback may not work.")
            self._ffplay_available = False
        else:
            self._ffplay_available = True

    def _find_ffplay_in_bundle(self) -> Path | None:
        ffplay_executable = "ffplay.exe" if sys.platform == "win32" else "ffplay"
        bundled_ffplay = get_resource_path(ffplay_executable)

        if bundled_ffplay.is_file():
            return bundled_ffplay

        path_ffplay = shutil.which(ffplay_executable)
        if path_ffplay:
            return Path(path_ffplay)

        return None

    def play_sound(self, file_path: Path):
        absolute_sound_path = get_resource_path(str(file_path))
        file_path_str = str(absolute_sound_path)

        if not os.path.exists(file_path_str):
            print(f"SoundPlayer Warning: Sound file not found: {file_path}")
            return

        if not self._ffplay_available:
            print(
                f"SoundPlayer Warning: ffplay is not available. Cannot play '{file_path}'"
            )

        def _play():
            try:
                command = [
                    str(self._ffplay_path),
                    "-nodisp",
                    "-autoexit",
                    "-loglevel",
                    "quiet",
                    "-i",
                    str(file_path),
                ]
                _ = subprocess.run(command, check=True, timeout=3)
            except subprocess.TimeoutExpired:
                print(f"SoundPlayer Error: Playback of {file_path} timed out.")
            except subprocess.CalledProcessError as e:
                error_output = e.stderr.decode() if e.stderr else "No stderr output"
                print(
                    f"SoundPlayer Error: ffplay failed to play {file_path_str}. "
                    + "Command: {' '.join(command)}. Error: {error_output.strip()}. "
                    + "Return code: {e.returncode}"
                )
            except Exception as e:
                print(
                    f"SoundPlayer Error: An unexpected error occurred while playing {file_path}: {e}"
                )

        threading.Thread(target=_play, daemon=True).start()

import logging
import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path

from poe_flux.utils.resource_utils import get_resource_path

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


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
            print(f"Found ffplay executable: {bundled_ffplay}")
            return bundled_ffplay

        path_ffplay = shutil.which(ffplay_executable)
        if path_ffplay:
            return Path(path_ffplay)

        return None

    def play_sound(self, file_path: Path):
        file_path = get_resource_path(file_path)

        if not os.path.exists(file_path):
            logging.warning(f"Warning: Sound file not found: {file_path}")
            return

        if not self._ffplay_available:
            logging.error(f"Error: 'ffplay' is not available. Cannot play '{file_path}'")

        def _play():
            try:
                command = [str(self._ffplay_path), "-nodisp", "-autoexit", "-loglevel", "quiet", "-i", str(file_path)]
                process = subprocess.run(command, check=True, timeout=3, capture_output=True, text=True)

                if process.stdout:
                    logging.info(f"ffplay stdout: {process.stdout.strip()}")
                if process.stderr:
                    logging.error(f"ffplay stderr: {process.stderr.strip()}")

            except subprocess.TimeoutExpired:
                logging.error(f"Error: Playback timed out for {file_path}.")
            except subprocess.CalledProcessError as e:
                error_output = e.stderr.decode() if e.stderr else "No stderr output."
                logging.error(
                    f"SoundPlayer Error: ffplay failed to play {file_path}. "
                    + "Command: {' '.join(command)}. Error: {error_output.strip()}. "
                    + "Return code: {e.returncode}"
                )
            except Exception as e:
                print(f"Error: An unexpected error occurred while playing {file_path}: {e}")

        threading.Thread(target=_play, daemon=True).start()

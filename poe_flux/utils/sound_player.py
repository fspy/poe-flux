import os
from pathlib import Path
import threading
import simpleaudio as sa


class SoundPlayer:
    def __init__(self):
        pass

    def play_sound(self, file_path: Path):
        if not os.path.exists(file_path):
            print(f"SoundPlayer Warning: Sound file not found: {file_path}")
            return

        if not file_path.lower().endswith(".wav"):
            print(
                f"SoundPlayer Warning: simpleaudio primarily supports WAV files. '{file_path}' might not play correctly."
            )

        def _play():
            try:
                wave_obj = sa.WaveObject.from_file(file_path)
                play_obj = wave_obj.play()
                play_obj.wait_done()
            except Exception as e:
                print(f"SoundPlayer Error: Could not play sound {file_path}: {e}")

        threading.Thread(target=_play, daemon=True).start()

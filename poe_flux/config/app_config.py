import configparser
import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class PathsConfig:
    poe_log_file: Path = (
        Path(os.environ.get("$HOME", "/"))
        / ".steam"
        / "steam"
        / "steamapps"
        / "common"
        / "Path of Exile"
        / "logs"
        / "Client.txt"
    )


@dataclass
class SoundConfig:
    enable_reflecting_mist_sound: bool = True
    enable_nameless_seer_sound: bool = True
    enable_originator_memory_sound: bool = True

    reflecting_mist_sound_file: Path = Path("assets/sounds/reflecting_mist.ogg")
    nameless_seer_sound_file: Path = Path("assets/sounds/nameless_seer.ogg")
    originator_memory_sound_file: Path = Path("assets/sounds/originator_memory.ogg")


@dataclass
class AppConfig:
    paths: PathsConfig = field(default_factory=PathsConfig)
    sound: SoundConfig = field(default_factory=SoundConfig)

    _config_parser: configparser.ConfigParser = field(init=False, repr=False)

    def __post_init__(self):
        self._config_parser = configparser.ConfigParser()

    @classmethod
    def load_from_file(cls, config_path: Path):
        instance = cls()

        if not config_path.exists():
            print(f"Error: Config file not found at {config_path}")
            return instance

        try:
            _ = instance._config_parser.read(config_path)

            if "paths" in instance._config_parser:
                paths_section = instance._config_parser["paths"]
                if "poe_log_file" in paths_section:
                    instance.paths.poe_log_file = Path(paths_section["poe_log_file"])

            if "sound" in instance._config_parser:
                sound_section = instance._config_parser["sound"]

                if "enable_reflecting_mist_sound" in sound_section:
                    instance.sound.enable_reflecting_mist_sound = (
                        sound_section.getboolean("enable_reflecting_mist_sound", True)
                    )
                if "reflecting_mist_sound_file" in sound_section:
                    instance.sound.reflecting_mist_sound_file = Path(
                        sound_section["reflecting_mist_sound_file"]
                    )

                if "enable_nameless_seer_sound" in sound_section:
                    instance.sound.enable_nameless_seer_sound = (
                        sound_section.getboolean("enable_nameless_seer_sound", True)
                    )
                if "nameless_seer_sound_file" in sound_section:
                    instance.sound.nameless_seer_sound_file = Path(
                        sound_section["nameless_seer_sound_file"]
                    )

                if "enable_originator_memory_sound" in sound_section:
                    instance.sound.enable_originator_memory_sound = (
                        sound_section.getboolean("enable_originator_memory_sound", True)
                    )
                if "originator_memory_sound_file" in sound_section:
                    instance.sound.originator_memory_sound_file = Path(
                        sound_section["originator_memory_sound_file"]
                    )

            print(f"Config loaded successfully from {config_path}")
            return instance

        except configparser.Error as e:
            print(f"Error parsing config file: {e}")
            return cls()
        except Exception as e:
            print(f"An unexpected error occurred while loading config: {e}")
            return cls()

    def save_to_file(self, config_path: Path):
        if "paths" not in self._config_parser:
            self._config_parser["paths"] = {}
        if "sound" not in self._config_parser:
            self._config_parser["sound"] = {}

        self._config_parser["paths"]["poe_log_file"] = str(self.paths.poe_log_file)
        self._config_parser["sound"]["enable_reflecting_mist_sound"] = str(
            self.sound.enable_reflecting_mist_sound
        )
        self._config_parser["sound"]["reflecting_mist_sound_file"] = str(
            self.sound.reflecting_mist_sound_file
        )
        self._config_parser["sound"]["enable_nameless_seer_sound"] = str(
            self.sound.enable_nameless_seer_sound
        )
        self._config_parser["sound"]["nameless_seer_sound_file"] = str(
            self.sound.nameless_seer_sound_file
        )
        self._config_parser["sound"]["enable_originator_memory_sound"] = str(
            self.sound.enable_originator_memory_sound
        )
        self._config_parser["sound"]["originator_memory_sound_file"] = str(
            self.sound.originator_memory_sound_file
        )

        try:
            with open(config_path, "w") as config_file:
                self._config_parser.write(config_file)
            print(f"Config saved successfully to {config_path}")
        except IOError as e:
            print(f"Error saving config file: {e}")
        except Exception as e:
            print(f"An unexpected error occurred while saving config: {e}")

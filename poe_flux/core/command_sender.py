import subprocess
import sys
import time


class CommandSender:
    def __init__(self):
        self.poe_window_class = "steam_app_238960"
        self.poe_window_name = "Path of Exile"
        self._check_xdotool_availability()

    def _check_xdotool_availability(self):
        try:
            _ = subprocess.run(["xdotool", "--version"], check=True, capture_output=True)
            self._is_xdotool_available = True
        except (subprocess.CalledProcessError, FileNotFoundError):
            self._is_xdotool_available = False
            print("xdotool is not available. automated commands will not function.")

    def _find_poe_window_id(self) -> str | None:
        window_id = None

        try:
            window_id_result = subprocess.run(
                ["xdotool", "search", "--class", self.poe_window_class],
                capture_output=True,
                text=True,
                check=False,
            )
            if window_id_result.stdout.strip():
                window_id = window_id_result.stdout.strip().splitlines()[-1]
        except Exception as e:
            print(f"Debug: xdotool search by class failed: {e}")

        if not window_id:
            try:
                window_id_result = subprocess.run(
                    ["xdotool", "search", "--name", self.poe_window_name], capture_output=True, text=True, check=False
                )
                if window_id_result.stdout.strip():
                    window_id = window_id_result.stdout.strip().splitlines()[-1]

            except Exception as e:
                print(f"Debug: xdotool search by name failed: {e}")

        return window_id

    def _run_cmd(self, command: list[str]):
        return subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def send_command(self, command: str):
        if not self._is_xdotool_available:
            print("Error: xdotool is not available. Cannot send command.")
            return False

        if sys.platform != "linux":
            print("Warning: This feature is only supported on Linux. Command will not be sent.")
            return False

        poe_window_id = self._find_poe_window_id()
        if not poe_window_id:
            print("Error: Path of Exile window not found.")
            return False

        try:
            self._run_cmd(["xdotool", "windowactivate", poe_window_id])
            time.sleep(0.1)

            self._run_cmd(["xdotool", "key", "--window", poe_window_id, "Return"])
            time.sleep(0.05)

            self._run_cmd(["xdotool", "type", "--clearmodifiers", "--delay", "2", command])
            time.sleep(0.05)

            self._run_cmd(["xdotool", "key", "--window", poe_window_id, "Return"])
            time.sleep(0.2)

            print(f"Command '{command}' sent to PoE window (ID: {poe_window_id}).")
            return True

        except subprocess.CalledProcessError as e:
            print(f"xdotool command failed. Command {' '.join(e.cmd)}, Error: {e.stderr.decode().strip()}")
            return False
        except Exception as e:
            print(f"An unexpected error occurred with xdotool: {e}")
            return False

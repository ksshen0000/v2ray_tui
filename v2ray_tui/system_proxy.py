import subprocess
from typing import Optional


class SystemProxy:
    def __init__(self, socks_port: int = 10808, http_port: int = 10809):
        self.socks_port = socks_port
        self.http_port = http_port
        self._enabled = False

    @property
    def enabled(self) -> bool:
        return self._enabled

    def enable(self) -> bool:
        if self._set_gnome_proxy(True):
            self._enabled = True
            return True
        return False

    def disable(self) -> bool:
        if self._set_gnome_proxy(False):
            self._enabled = False
            return True
        return False

    def _set_gnome_proxy(self, enable: bool) -> bool:
        try:
            if enable:
                subprocess.run(
                    ["gsettings", "set", "org.gnome.system.proxy", "mode", "manual"],
                    check=True,
                    capture_output=True,
                )
                subprocess.run(
                    ["gsettings", "set", "org.gnome.system.proxy.socks", "host", "127.0.0.1"],
                    check=True,
                    capture_output=True,
                )
                subprocess.run(
                    ["gsettings", "set", "org.gnome.system.proxy.socks", "port", str(self.socks_port)],
                    check=True,
                    capture_output=True,
                )
                subprocess.run(
                    ["gsettings", "set", "org.gnome.system.proxy.http", "host", "127.0.0.1"],
                    check=True,
                    capture_output=True,
                )
                subprocess.run(
                    ["gsettings", "set", "org.gnome.system.proxy.http", "port", str(self.http_port)],
                    check=True,
                    capture_output=True,
                )
            else:
                subprocess.run(
                    ["gsettings", "set", "org.gnome.system.proxy", "mode", "none"],
                    check=True,
                    capture_output=True,
                )
            return True
        except Exception:
            return False

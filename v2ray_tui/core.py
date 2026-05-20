import json
import os
import subprocess
import tempfile
from typing import Optional

from v2ray_tui.config import AppConfig
from v2ray_tui.node import Node
from v2ray_tui.xray_config import build_xray_config


class CoreManager:
    def __init__(self, config: AppConfig):
        self.config = config
        self.process: Optional[subprocess.Popen] = None
        self.config_file: Optional[str] = None

    def is_running(self) -> bool:
        return self.process is not None and self.process.poll() is None

    def start(self, node: Node) -> bool:
        self.stop()
        xray_config = build_xray_config(
            node,
            socks_port=self.config.inbound_socks_port,
            http_port=self.config.inbound_http_port,
        )
        fd, path = tempfile.mkstemp(suffix=".json", prefix="v2ray_tui_")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(xray_config, f, indent=2)
        self.config_file = path
        core_path = self.config.core_path
        try:
            self.process = subprocess.Popen(
                [core_path, "-c", path],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                stdin=subprocess.DEVNULL,
            )
            return True
        except FileNotFoundError:
            return False
        except Exception:
            return False

    def stop(self):
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=3)
            except Exception:
                try:
                    self.process.kill()
                except Exception:
                    pass
            self.process = None
        if self.config_file and os.path.exists(self.config_file):
            try:
                os.remove(self.config_file)
            except Exception:
                pass
            self.config_file = None

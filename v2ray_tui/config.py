import json
import os
from typing import Any, Dict, List, Optional

from v2ray_tui.node import Node


DEFAULT_CONFIG = {
    "subscriptions": [],
    "current_node": None,
    "inbound_socks_port": 10808,
    "inbound_http_port": 10809,
    "core_path": "xray",
    "auto_start_core": False,
    "auto_set_system_proxy": False,
}


class AppConfig:
    def __init__(self, path: Optional[str] = None):
        if path is None:
            config_dir = os.path.expanduser("~/.config/v2ray_tui")
            os.makedirs(config_dir, exist_ok=True)
            path = os.path.join(config_dir, "config.json")
        self.path = path
        self.data: Dict[str, Any] = self._load()

    def _load(self) -> Dict[str, Any]:
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    return {**DEFAULT_CONFIG, **json.load(f)}
            except Exception:
                pass
        return DEFAULT_CONFIG.copy()

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Failed to save config: {e}")

    @property
    def subscriptions(self) -> List[Dict[str, Any]]:
        return self.data.get("subscriptions", [])

    @subscriptions.setter
    def subscriptions(self, value: List[Dict[str, Any]]):
        self.data["subscriptions"] = value
        self.save()

    def add_subscription(self, name: str, url: str):
        subs = self.subscriptions
        subs.append({"name": name, "url": url, "nodes": []})
        self.subscriptions = subs

    def remove_subscription(self, index: int):
        subs = self.subscriptions
        if 0 <= index < len(subs):
            subs.pop(index)
            self.subscriptions = subs

    def update_subscription_nodes(self, index: int, nodes: List[Node]):
        subs = self.subscriptions
        if 0 <= index < len(subs):
            subs[index]["nodes"] = [n.to_dict() for n in nodes]
            self.subscriptions = subs

    def get_subscription_nodes(self, index: int) -> List[Node]:
        subs = self.subscriptions
        if 0 <= index < len(subs):
            return [Node.from_dict(n) for n in subs[index].get("nodes", [])]
        return []

    @property
    def current_node(self) -> Optional[Node]:
        cn = self.data.get("current_node")
        if cn:
            return Node.from_dict(cn)
        return None

    @current_node.setter
    def current_node(self, node: Optional[Node]):
        self.data["current_node"] = node.to_dict() if node else None
        self.save()

    @property
    def inbound_socks_port(self) -> int:
        return self.data.get("inbound_socks_port", 10808)

    @property
    def inbound_http_port(self) -> int:
        return self.data.get("inbound_http_port", 10809)

    @property
    def core_path(self) -> str:
        return self.data.get("core_path", "xray")

    @property
    def auto_start_core(self) -> bool:
        return self.data.get("auto_start_core", False)

    @property
    def auto_set_system_proxy(self) -> bool:
        return self.data.get("auto_set_system_proxy", False)

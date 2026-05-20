from dataclasses import dataclass, field
from typing import Any, Dict, Optional
import json

@dataclass
class Node:
    name: str = "Unknown"
    type: str = ""  # vmess, vless, ss, trojan
    server: str = ""
    port: int = 0
    settings: Dict[str, Any] = field(default_factory=dict)
    raw_link: str = ""
    latency: Optional[int] = None  # ms

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "type": self.type,
            "server": self.server,
            "port": self.port,
            "settings": self.settings,
            "raw_link": self.raw_link,
            "latency": self.latency,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Node":
        return cls(
            name=d.get("name", "Unknown"),
            type=d.get("type", ""),
            server=d.get("server", ""),
            port=d.get("port", 0),
            settings=d.get("settings", {}),
            raw_link=d.get("raw_link", ""),
            latency=d.get("latency"),
        )

    def display_name(self) -> str:
        if len(self.name) > 35:
            return self.name[:32] + "..."
        return self.name

    def __str__(self) -> str:
        return f"{self.name} ({self.type})"

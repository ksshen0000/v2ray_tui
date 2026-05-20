import json
from typing import Any, Dict, Optional

from v2ray_tui.node import Node


def build_xray_config(node: Node, socks_port: int = 10808, http_port: int = 10809) -> Dict[str, Any]:
    config = {
        "log": {"loglevel": "warning"},
        "inbounds": [
            {
                "tag": "socks-in",
                "port": socks_port,
                "listen": "127.0.0.1",
                "protocol": "socks",
                "settings": {"auth": "noauth", "udp": True, "ip": "127.0.0.1"},
                "sniffing": {"enabled": True, "destOverride": ["http", "tls"]},
            },
            {
                "tag": "http-in",
                "port": http_port,
                "listen": "127.0.0.1",
                "protocol": "http",
                "settings": {},
                "sniffing": {"enabled": True, "destOverride": ["http", "tls"]},
            },
        ],
        "outbounds": [
            build_outbound(node),
            {"tag": "direct", "protocol": "freedom", "settings": {}},
            {"tag": "block", "protocol": "blackhole", "settings": {}}
        ],
        "routing": {
            "domainStrategy": "IPIfNonMatch",
            "rules": [
                {"type": "field", "ip": ["geoip:private"], "outboundTag": "direct"},
                {"type": "field", "domain": ["geosite:cn"], "outboundTag": "direct"},
            ],
        },
        "dns": {"servers": ["8.8.8.8", "1.1.1.1", "223.5.5.5"]},
    }
    return config


def build_outbound(node: Node) -> Dict[str, Any]:
    if node.type == "vmess":
        s = node.settings
        outbound = {
            "tag": "proxy",
            "protocol": "vmess",
            "settings": {
                "vnext": [
                    {
                        "address": node.server,
                        "port": node.port,
                        "users": [
                            {
                                "id": s.get("id", ""),
                                "alterId": s.get("aid", 0),
                                "security": s.get("scy", "auto"),
                            }
                        ],
                    }
                ]
            },
            "streamSettings": {
                "network": s.get("net", "tcp"),
                "security": s.get("tls", ""),
            },
        }
        if s.get("tls") == "tls":
            outbound["streamSettings"]["tlsSettings"] = {
                "serverName": s.get("sni") or node.server,
                "allowInsecure": False,
            }
        net = s.get("net", "tcp")
        if net in ("ws", "websocket"):
            outbound["streamSettings"]["wsSettings"] = {
                "path": s.get("path", "/"),
                "headers": {"Host": s.get("host") or node.server},
            }
        elif net == "grpc":
            outbound["streamSettings"]["grpcSettings"] = {
                "serviceName": s.get("path", ""),
            }
        return outbound

    elif node.type == "vless":
        s = node.settings
        outbound = {
            "tag": "proxy",
            "protocol": "vless",
            "settings": {
                "vnext": [
                    {
                        "address": node.server,
                        "port": node.port,
                        "users": [
                            {
                                "id": s.get("id", ""),
                                "flow": s.get("flow", ""),
                                "encryption": s.get("encryption", "none"),
                            }
                        ],
                    }
                ]
            },
            "streamSettings": {
                "network": s.get("type", "tcp"),
                "security": s.get("security", "tls"),
            },
        }
        if s.get("security") == "tls":
            outbound["streamSettings"]["tlsSettings"] = {
                "serverName": s.get("sni") or node.server,
                "allowInsecure": False,
            }
        net = s.get("type", "tcp")
        if net in ("ws", "websocket"):
            outbound["streamSettings"]["wsSettings"] = {
                "path": s.get("path", "/"),
                "headers": {"Host": s.get("host") or node.server},
            }
        elif net == "grpc":
            outbound["streamSettings"]["grpcSettings"] = {
                "serviceName": s.get("path", ""),
            }
        return outbound

    elif node.type == "trojan":
        s = node.settings
        outbound = {
            "tag": "proxy",
            "protocol": "trojan",
            "settings": {
                "servers": [
                    {
                        "address": node.server,
                        "port": node.port,
                        "password": s.get("password", ""),
                    }
                ]
            },
            "streamSettings": {
                "network": s.get("type", "tcp"),
                "security": s.get("security", "tls"),
            },
        }
        if s.get("security") == "tls":
            outbound["streamSettings"]["tlsSettings"] = {
                "serverName": s.get("sni") or node.server,
                "allowInsecure": False,
            }
        net = s.get("type", "tcp")
        if net in ("ws", "websocket"):
            outbound["streamSettings"]["wsSettings"] = {
                "path": s.get("path", "/"),
                "headers": {"Host": s.get("host") or node.server},
            }
        elif net == "grpc":
            outbound["streamSettings"]["grpcSettings"] = {
                "serviceName": s.get("path", ""),
            }
        return outbound

    elif node.type == "ss":
        s = node.settings
        outbound = {
            "tag": "proxy",
            "protocol": "shadowsocks",
            "settings": {
                "servers": [
                    {
                        "address": node.server,
                        "port": node.port,
                        "method": s.get("method", "aes-256-gcm"),
                        "password": s.get("password", ""),
                    }
                ]
            },
            "streamSettings": {"network": "tcp"},
        }
        return outbound

    return {"tag": "proxy", "protocol": "freedom", "settings": {}}

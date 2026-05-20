import base64
import json
import re
import urllib.parse
from typing import List

import requests

from v2ray_tui.node import Node


def fetch_subscription(url: str, timeout: int = 30) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    resp = requests.get(url, headers=headers, timeout=timeout)
    resp.raise_for_status()
    # Try to detect encoding
    content = resp.text
    return content


def parse_base64_links(text: str) -> List[str]:
    # Some subscriptions return base64 of the whole text
    try:
        decoded = base64.b64decode(text).decode("utf-8")
        links = [line.strip() for line in decoded.splitlines() if line.strip()]
        return links
    except Exception:
        # Maybe it's plain text with one base64 link per line
        links = [line.strip() for line in text.splitlines() if line.strip()]
        result = []
        for link in links:
            try:
                decoded = base64.b64decode(link).decode("utf-8")
                result.append(decoded)
            except Exception:
                result.append(link)
        return result


def parse_vmess(link: str) -> Node:
    # vmess://base64json
    payload = link[len("vmess://"):]
    # Padding
    payload += "=" * (-len(payload) % 4)
    data = json.loads(base64.b64decode(payload).decode("utf-8"))
    node = Node(
        name=data.get("ps", "vmess node"),
        type="vmess",
        server=data.get("add", ""),
        port=int(data.get("port", 0)),
        settings={
            "id": data.get("id", ""),
            "aid": int(data.get("aid", 0)),
            "scy": data.get("scy", "auto"),
            "net": data.get("net", "tcp"),
            "type": data.get("type", "none"),
            "host": data.get("host", ""),
            "path": data.get("path", ""),
            "tls": data.get("tls", ""),
            "sni": data.get("sni", ""),
        },
        raw_link=link,
    )
    return node


def parse_vless(link: str) -> Node:
    # vless://uuid@server:port?params#name
    parsed = urllib.parse.urlparse(link)
    query = urllib.parse.parse_qs(parsed.query)
    node = Node(
        name=urllib.parse.unquote(parsed.fragment) if parsed.fragment else "vless node",
        type="vless",
        server=parsed.hostname or "",
        port=parsed.port or 443,
        settings={
            "id": parsed.username or "",
            "flow": query.get("flow", [""])[0],
            "encryption": query.get("encryption", ["none"])[0],
            "security": query.get("security", ["tls"])[0],
            "sni": query.get("sni", [""])[0],
            "type": query.get("type", ["tcp"])[0],
            "host": query.get("host", [""])[0],
            "path": query.get("path", [""])[0],
        },
        raw_link=link,
    )
    return node


def parse_trojan(link: str) -> Node:
    # trojan://password@server:port?params#name
    parsed = urllib.parse.urlparse(link)
    query = urllib.parse.parse_qs(parsed.query)
    node = Node(
        name=urllib.parse.unquote(parsed.fragment) if parsed.fragment else "trojan node",
        type="trojan",
        server=parsed.hostname or "",
        port=parsed.port or 443,
        settings={
            "password": parsed.username or "",
            "security": query.get("security", ["tls"])[0],
            "sni": query.get("sni", [""])[0],
            "type": query.get("type", ["tcp"])[0],
            "host": query.get("host", [""])[0],
            "path": query.get("path", [""])[0],
        },
        raw_link=link,
    )
    return node


def parse_ss(link: str) -> Node:
    # ss://method:password@server:port#name
    # or ss://base64(method:password)@server:port#name
    parsed = urllib.parse.urlparse(link)
    name = urllib.parse.unquote(parsed.fragment) if parsed.fragment else "ss node"
    server = parsed.hostname or ""
    port = parsed.port or 8388

    userinfo = parsed.username or ""
    if parsed.password:
        method = userinfo
        password = parsed.password
    else:
        # base64 encoded userinfo
        userinfo_b64 = userinfo + "=" * (-len(userinfo) % 4)
        decoded = base64.b64decode(userinfo_b64).decode("utf-8")
        if ":" in decoded:
            method, password = decoded.split(":", 1)
        else:
            method = decoded
            password = ""

    node = Node(
        name=name,
        type="ss",
        server=server,
        port=port,
        settings={
            "method": method,
            "password": password,
        },
        raw_link=link,
    )
    return node


def parse_link(link: str) -> Node:
    link = link.strip()
    if link.startswith("vmess://"):
        return parse_vmess(link)
    elif link.startswith("vless://"):
        return parse_vless(link)
    elif link.startswith("trojan://"):
        return parse_trojan(link)
    elif link.startswith("ss://"):
        return parse_ss(link)
    else:
        return Node(name="Unknown", type="unknown", raw_link=link)


def update_subscription(url: str) -> List[Node]:
    text = fetch_subscription(url)
    links = parse_base64_links(text)
    nodes = []
    for link in links:
        try:
            node = parse_link(link)
            if node.type != "unknown":
                nodes.append(node)
        except Exception:
            continue
    return nodes

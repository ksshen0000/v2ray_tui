# V2Ray TUI

A terminal-based proxy manager for Linux, inspired by v2rayN (Windows) and ClashX (macOS).

## Features

- **TUI Interface**: Built with [Textual](https://textual.textualize.io/), run entirely in terminal
- **Subscription Management**: Add / delete / update proxy subscriptions
- **Node Parsing**: Supports `vmess://`, `vless://`, `trojan://`, `ss://` links from base64-encoded subscriptions
- **Core Integration**: Generates Xray config and controls `xray` core (or compatible forks like `xray-core`)
- **System Proxy**: Toggle GNOME system proxy via `gsettings` (manual mode)
- **Persistent Config**: Saves subscriptions and last selected node to `~/.config/v2ray_tui/config.json`

## Requirements

- Python >= 3.8
- [xray-core](https://github.com/XTLS/Xray-core) installed and available in `$PATH` as `xray`
- GNOME desktop environment (for system proxy toggle via gsettings)

## Install

```bash
pip install -r requirements.txt
```

## Usage

```bash
python -m v2ray_tui
```

Or run directly:

```bash
python v2ray_tui/app.py
```

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `a` | Add subscription |
| `r` | Refresh (update) current subscription |
| `s` | Start / Stop Xray core with selected node |
| `p` | Toggle system proxy |
| `q` | Quit |

## How It Works

1. Add a subscription URL (`a`). The app fetches and parses the base64-encoded node list.
2. Select a node from the table.
3. Press `s` to start the Xray core. The app generates a temporary JSON config with SOCKS5 (10808) and HTTP (10809) inbounds.
4. Press `p` to enable GNOME system proxy to route traffic through the local SOCKS/HTTP proxy.

## Notes

- Only **base64-encoded plain link subscriptions** are supported for now (most common airport format). Clash YAML / JSON subscriptions are not yet supported.
- The app acts as a **frontend / manager**; the actual proxy engine is `xray-core`, which you must install separately.
- System proxy toggle uses `gsettings` and works best on GNOME. For other DEs (KDE, i3, etc.), you can set proxy manually to `127.0.0.1:10808` (SOCKS5) or `127.0.0.1:10809` (HTTP).

## License

MIT

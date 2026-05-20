from textual.screen import Screen
from textual.widgets import Footer, Header, Static
from textual.containers import Horizontal, Vertical
from textual.reactive import reactive
from textual.worker import Worker, WorkerState

from v2ray_tui.config import AppConfig
from v2ray_tui.core import CoreManager
from v2ray_tui.node import Node
from v2ray_tui.screens.add_sub_screen import AddSubScreen
from v2ray_tui.subscription import update_subscription
from v2ray_tui.system_proxy import SystemProxy
from v2ray_tui.widgets.log_view import LogView
from v2ray_tui.widgets.node_table import NodeTable
from v2ray_tui.widgets.sub_list import SubList


class MainScreen(Screen):
    BINDINGS = [
        ("q", "quit", "Quit"),
        ("r", "refresh", "Refresh Sub"),
        ("a", "add_sub", "Add Sub"),
        ("s", "toggle_core", "Start/Stop Core"),
        ("p", "toggle_proxy", "Toggle System Proxy"),
    ]

    current_nodes = reactive(list)
    current_sub_index = reactive(0)
    core_running = reactive(False)
    proxy_enabled = reactive(False)
    current_node_name = reactive("")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.config = AppConfig()
        self.core_manager = CoreManager(self.config)
        self.system_proxy = SystemProxy(
            socks_port=self.config.inbound_socks_port,
            http_port=self.config.inbound_http_port,
        )

    def compose(self):
        yield Header(show_clock=True)
        with Horizontal(id="main_layout"):
            yield SubList(id="sub_list")
            with Vertical(id="right_panel"):
                yield Static(
                    self._build_status_text(), id="status_bar"
                )
                yield NodeTable(id="node_table")
                yield LogView(id="log_view")
        yield Footer()

    def _build_status_text(self) -> str:
        core_status = "[green]Running[/]" if self.core_running else "[red]Stopped[/]"
        proxy_status = "[green]On[/]" if self.proxy_enabled else "[red]Off[/]"
        node = self.current_node_name or "None"
        return f"Core: {core_status} | Proxy: {proxy_status} | Node: {node}"

    def on_mount(self):
        sub_list = self.query_one("#sub_list", SubList)
        sub_list.subs = self.config.subscriptions
        sub_list.selected_index = 0
        if self.config.subscriptions:
            self._load_nodes_for_sub(0)
        cn = self.config.current_node
        if cn:
            self.current_node_name = cn.name
        self._update_status_bar()

    def _update_status_bar(self):
        try:
            bar = self.query_one("#status_bar", Static)
            bar.update(self._build_status_text())
        except Exception:
            pass

    def watch_core_running(self, val: bool):
        self._update_status_bar()

    def watch_proxy_enabled(self, val: bool):
        self._update_status_bar()

    def watch_current_node_name(self, val: str):
        self._update_status_bar()
        try:
            node_table = self.query_one("#node_table", NodeTable)
            node_table.current_node_name = val
        except Exception:
            pass

    def _load_nodes_for_sub(self, index: int):
        self.current_sub_index = index
        nodes = self.config.get_subscription_nodes(index)
        self.current_nodes = nodes
        try:
            node_table = self.query_one("#node_table", NodeTable)
            node_table.nodes = nodes
        except Exception:
            pass

    def on_sub_list_sub_selected(self, event: SubList.SubSelected):
        self._load_nodes_for_sub(event.index)

    def on_sub_list_add_sub(self, event: SubList.AddSub):
        self.action_add_sub()

    def on_sub_list_delete_sub(self, event: SubList.DeleteSub):
        subs = self.config.subscriptions
        if 0 <= event.index < len(subs):
            subs.pop(event.index)
            self.config.subscriptions = subs
            self.query_one("#sub_list", SubList).subs = subs
            self._load_nodes_for_sub(0)
            self._log(f"Deleted subscription {event.index}")

    def on_sub_list_update_sub(self, event: SubList.UpdateSub):
        self._do_update_sub(event.index)

    def _do_update_sub(self, index: int):
        subs = self.config.subscriptions
        if not (0 <= index < len(subs)):
            return
        url = subs[index].get("url", "")
        if not url:
            self._log("[red]No URL for subscription[/red]")
            return
        self._log(f"Updating subscription {subs[index].get('name', index)}...")

        def work():
            try:
                nodes = update_subscription(url)
                return nodes
            except Exception as e:
                return e

        self.run_worker(work, thread=True)

    def on_worker_state_changed(self, event: Worker.StateChanged) -> None:
        if event.state == WorkerState.SUCCESS:
            result = event.worker.result
            if isinstance(result, Exception):
                self._log(f"[red]Update failed: {result}[/red]")
            elif isinstance(result, list):
                self.config.update_subscription_nodes(self.current_sub_index, result)
                self._load_nodes_for_sub(self.current_sub_index)
                sub_list = self.query_one("#sub_list", SubList)
                sub_list.subs = self.config.subscriptions
                self._log(f"[green]Updated, got {len(result)} nodes[/green]")

    def action_add_sub(self):
        def callback(result):
            if result:
                name, url = result
                self.config.add_subscription(name, url)
                self.query_one("#sub_list", SubList).subs = self.config.subscriptions
                self._log(f"Added subscription: {name}")
        self.app.push_screen(AddSubScreen(), callback)

    def action_refresh(self):
        self._do_update_sub(self.current_sub_index)

    def action_toggle_core(self):
        node_table = self.query_one("#node_table", NodeTable)
        node = node_table.get_selected_node()
        if not node and self.config.current_node:
            node = self.config.current_node
        if not node:
            self._log("[red]No node selected[/red]")
            return

        if self.core_manager.is_running():
            self.core_manager.stop()
            self.core_running = False
            self._log("[yellow]Core stopped[/yellow]")
        else:
            ok = self.core_manager.start(node)
            if ok:
                self.core_running = True
                self.current_node_name = node.name
                self.config.current_node = node
                self._log(f"[green]Core started with {node.name}[/green]")
            else:
                self._log("[red]Failed to start core. Is xray installed?[/red]")

    def action_toggle_proxy(self):
        if self.proxy_enabled:
            if self.system_proxy.disable():
                self.proxy_enabled = False
                self._log("[yellow]System proxy disabled[/yellow]")
            else:
                self._log("[red]Failed to disable system proxy[/red]")
        else:
            if self.system_proxy.enable():
                self.proxy_enabled = True
                self._log("[green]System proxy enabled[/green]")
            else:
                self._log("[red]Failed to enable system proxy (gsettings required)[/red]")

    def _log(self, message: str):
        try:
            log_view = self.query_one("#log_view", LogView)
            log_view.log(message)
        except Exception:
            pass

    def action_quit(self):
        self.core_manager.stop()
        if self.proxy_enabled:
            self.system_proxy.disable()
        self.app.exit()

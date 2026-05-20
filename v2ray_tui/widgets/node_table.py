from textual.widgets import DataTable, Static
from textual.reactive import reactive
from textual.containers import Vertical

from v2ray_tui.node import Node


class NodeTable(Vertical):
    nodes = reactive(list)
    current_node_name = reactive(None)

    def compose(self):
        self.table = DataTable(id="node_table")
        self.table.cursor_type = "row"
        self.table.zebra_stripes = True
        self._key_to_node = {}
        yield self.table

    def watch_nodes(self, nodes: list):
        self.table.clear(columns=True)
        self.table.add_columns("Name", "Type", "Server", "Port", "Latency")
        self._key_to_node.clear()
        used_keys = set()
        for node in nodes:
            latency = f"{node.latency}ms" if node.latency else "-"
            style = "bold green" if self.current_node_name and node.name == self.current_node_name else None
            key = node.name
            suffix = 1
            original_key = key
            while key in used_keys:
                key = f"{original_key}_{suffix}"
                suffix += 1
            used_keys.add(key)
            self._key_to_node[key] = node
            self.table.add_row(
                node.display_name(),
                node.type.upper(),
                node.server,
                str(node.port),
                latency,
                key=key,
            )

    def watch_current_node_name(self, name: str):
        self.watch_nodes(self.nodes)

    def get_selected_node(self) -> Node | None:
        if self.table.cursor_row is None:
            return None
        if not (0 <= self.table.cursor_row < len(self.table.ordered_rows)):
            return None
        row_key = self.table.ordered_rows[self.table.cursor_row]
        return self._key_to_node.get(row_key.value)

from textual.widgets import ListView, ListItem, Label, Button, Static
from textual.reactive import reactive
from textual.containers import Vertical, Horizontal
from textual.message import Message


class SubList(Vertical):
    subs = reactive(list)
    selected_index = reactive(0)

    def compose(self):
        yield Static("[b]Subscriptions[/b]", id="sub_title")
        self.list_view = ListView(id="sub_listview")
        yield self.list_view
        with Horizontal(id="sub_buttons"):
            yield Button("Add", id="btn_add_sub", variant="primary")
            yield Button("Del", id="btn_del_sub", variant="error")
            yield Button("Update", id="btn_update_sub", variant="warning")

    def watch_subs(self, subs: list):
        self.list_view.clear()
        for idx, sub in enumerate(subs):
            name = sub.get("name", f"Sub {idx}")
            count = len(sub.get("nodes", []))
            item = ListItem(Label(f"{name} ({count} nodes)"))
            self.list_view.append(item)

    def watch_selected_index(self, idx: int):
        if 0 <= idx < len(self.list_view.children):
            self.list_view.index = idx

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        self.selected_index = self.list_view.index or 0
        self.post_message(self.SubSelected(self.selected_index))

    class SubSelected(Message):
        def __init__(self, index: int) -> None:
            self.index = index
            super().__init__()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn_add_sub":
            self.post_message(self.AddSub())
        elif event.button.id == "btn_del_sub":
            self.post_message(self.DeleteSub(self.selected_index))
        elif event.button.id == "btn_update_sub":
            self.post_message(self.UpdateSub(self.selected_index))

    class AddSub(Message):
        pass

    class DeleteSub(Message):
        def __init__(self, index: int) -> None:
            self.index = index
            super().__init__()

    class UpdateSub(Message):
        def __init__(self, index: int) -> None:
            self.index = index
            super().__init__()

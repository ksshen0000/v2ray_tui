from textual.screen import Screen
from textual.widgets import Button, Input, Label, Static
from textual.containers import Vertical, Horizontal


class AddSubScreen(Screen):
    CSS = """
    AddSubScreen {
        align: center middle;
    }
    #dialog {
        width: 60;
        height: auto;
        border: thick $background 80%;
        padding: 1 2;
        background: $surface;
    }
    """

    def compose(self):
        with Vertical(id="dialog"):
            yield Label("[b]Add Subscription[/b]", id="title")
            yield Label("Name:")
            self.name_input = Input(placeholder="e.g. My Airport")
            yield self.name_input
            yield Label("URL:")
            self.url_input = Input(placeholder="https://example.com/sub")
            yield self.url_input
            with Horizontal(id="buttons"):
                yield Button("Add", id="add", variant="success")
                yield Button("Cancel", id="cancel", variant="primary")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "add":
            name = self.name_input.value.strip()
            url = self.url_input.value.strip()
            if name and url:
                self.dismiss((name, url))
            else:
                self.dismiss(None)
        else:
            self.dismiss(None)

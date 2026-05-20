from textual.widgets import RichLog, Static
from textual.containers import Vertical


class LogView(Vertical):
    def compose(self):
        yield Static("[b]Logs[/b]", id="log_title")
        self.rich_log = RichLog(id="log_view", highlight=True, markup=True)
        yield self.rich_log

    def log(self, message: str):
        self.rich_log.write(message)

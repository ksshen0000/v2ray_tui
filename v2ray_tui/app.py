from textual.app import App

from v2ray_tui.screens.main_screen import MainScreen


class V2RayTUI(App):
    CSS_PATH = None

    def on_mount(self):
        self.push_screen(MainScreen())


def main():
    app = V2RayTUI()
    app.run()


if __name__ == "__main__":
    main()

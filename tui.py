from textual.app import App, ComposeResult
from textual.containers import Horizontal, VerticalScroll, Container
from textual.widgets import Header, Footer, Button, Label, Log, Static, Input, Select
from textual.reactive import reactive
from textual.screen import ModalScreen
import asyncio

from agent import RobloxAgent

class ConfigInput(ModalScreen[tuple[str, str]]):
    """Modal screen to set Join Configuration."""

    def compose(self) -> ComposeResult:
        with Container(id="dialog"):
            yield Label("Join Configuration", classes="dialog-title")
            yield Select((("Place ID", "Place ID"), ("Job ID (Place,Job)", "Job ID"), ("PS Link", "PS Link"), ("Own Server", "Own Server")), id="config-type", prompt="Select Config Type")
            yield Input(placeholder="Enter ID or Link...", id="config-val")
            with Horizontal(classes="dialog-buttons"):
                yield Button("Cancel", id="cancel", variant="error")
                yield Button("Save", id="save-config", variant="success")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel":
            self.dismiss(None)
        elif event.button.id == "save-config":
            c_type = self.query_one("#config-type", Select).value
            c_val = self.query_one("#config-val", Input).value
            if c_type and c_type != Select.BLANK:
                self.dismiss((str(c_type), c_val))
            else:
                self.dismiss(None)

class GridConfigInput(ModalScreen[tuple[int, int, str]]):
    """Modal screen for Auto Grid settings."""

    def compose(self) -> ComposeResult:
        with Container(id="dialog"):
            yield Label("Auto Grid Settings", classes="dialog-title")
            yield Input(placeholder="Rows (e.g. 2)", id="grid-rows", value="2")
            yield Input(placeholder="Columns (e.g. 2)", id="grid-cols", value="2")
            yield Select((("Small", "small"), ("Fullscreen", "fullscreen")), id="grid-size", value="small")
            with Horizontal(classes="dialog-buttons"):
                yield Button("Cancel", id="cancel", variant="error")
                yield Button("Apply", id="apply-grid", variant="success")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel":
            self.dismiss(None)
        elif event.button.id == "apply-grid":
            try:
                rows = int(self.query_one("#grid-rows", Input).value)
                cols = int(self.query_one("#grid-cols", Input).value)
                size = str(self.query_one("#grid-size", Select).value)
                self.dismiss((rows, cols, size))
            except:
                self.dismiss(None)

class CookieInput(ModalScreen[str]):
    """Modal screen to input Roblox cookie."""

    def compose(self) -> ComposeResult:
        with Container(id="dialog"):
            yield Label("Enter .ROBLOSECURITY Cookie:", classes="dialog-title")
            yield Input(placeholder="_|WARNING:-DO-NOT-SHARE-THIS...|", id="cookie-input", password=True)
            with Horizontal(classes="dialog-buttons"):
                yield Button("Cancel", id="cancel", variant="error")
                yield Button("Inject", id="inject-confirm", variant="success")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel":
            self.dismiss("")
        elif event.button.id == "inject-confirm":
            val = self.query_one("#cookie-input", Input).value
            self.dismiss(val)

class PackageControl(Static):
    """Widget to control a single Roblox package."""
    status = reactive("Stopped")

    def __init__(self, package_name: str, agent: RobloxAgent):
        super().__init__()
        self.package_name = package_name
        self.agent = agent
        
    def compose(self) -> ComposeResult:
        safe_name = self.package_name.replace(".", "_")
        with Horizontal():
            yield Label(f"{self.package_name}", classes="pkg-name")
            yield Label(self.status, id=f"status-{safe_name}", classes="pkg-status")
            yield Button("Start", variant="success", id=f"start-{safe_name}")
            yield Button("Stop", variant="error", id=f"stop-{safe_name}")
            yield Button("Inject", variant="primary", id=f"inject-{safe_name}")
            yield Button("Config", variant="default", id=f"config-{safe_name}")

    def on_mount(self) -> None:
        self.update_status()
        self.set_interval(5.0, self.update_status)

    def update_status(self):
        is_run = self.agent.is_running(self.package_name)
        self.status = "Running" if is_run else "Stopped"
        safe_name = self.package_name.replace(".", "_")
        status_label = self.query_one(f"#status-{safe_name}", Label)
        
        if is_run:
            status_label.update("[b green]Running[/b green]")
        else:
            status_label.update("[b red]Stopped[/b red]")

class RejoinerApp(App):
    """TUI for Roblox Rejoiner."""
    
    CSS = """
    PackageControl {
        layout: horizontal;
        height: 3;
        margin: 1;
        background: $panel;
        padding: 0 1;
        align-vertical: middle;
    }
    
    .pkg-name {
        width: 30%;
        content-align-vertical: middle;
        text-style: bold;
    }
    
    .pkg-status {
        width: 15%;
        content-align-vertical: middle;
    }
    
    Button {
        margin: 0 1;
    }
    
    Log {
        height: 1fr;
        margin: 1;
        border: solid $accent;
    }
    
    #dialog {
        background: $surface;
        border: thick $background 80%;
        width: 60%;
        height: auto;
        padding: 2;
        align: center middle;
    }
    
    .dialog-title {
        width: 100%;
        margin-bottom: 1;
        text-align: center;
        text-style: bold;
    }
    
    .dialog-buttons {
        align: center middle;
        height: auto;
        margin-top: 1;
    }
    
    #global-actions {
        layout: horizontal;
        height: 3;
        margin: 1;
        align-horizontal: center;
    }
    """

    def __init__(self):
        super().__init__()
        self.agent = RobloxAgent()
        self.packages = ["com.roblox.client", "com.roblox.cliena", "com.roblox.clienb"]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        
        with Horizontal(id="global-actions"):
            yield Button("Apply Auto Grid", variant="warning", id="global-grid")
            
        with VerticalScroll():
            for pkg in self.packages:
                yield PackageControl(pkg, self.agent)
                
            yield Log(id="console_log", highlight=True)
            
        yield Footer()

    def on_mount(self) -> None:
        self.log_msg("Roblox Rejoiner TUI Started.")
        if self.agent.is_windows:
            self.log_msg("Running in MOCK mode on Windows.")

    def log_msg(self, message: str):
        console = self.query_one("#console_log", Log)
        console.write_line(message)
        self.agent.log(message)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        button_id = event.button.id
        if not button_id:
            return
            
        if button_id == "global-grid":
            def grid_callback(res):
                if res:
                    rows, cols, size = res
                    self.log_msg(f"Applying Auto Grid: {rows}x{cols} ({size})")
                    success, msg = self.agent.auto_grid(self.packages, rows, cols, size)
                    self.log_msg(f"Grid Result: {msg}")
            self.push_screen(GridConfigInput(), grid_callback)
            return

        action = button_id.split("-")[0]
        
        pkg_control = event.button.parent
        while pkg_control and not hasattr(pkg_control, 'package_name'):
            pkg_control = pkg_control.parent
            
        if not pkg_control:
            return
            
        pkg_name = pkg_control.package_name
        
        if action == "start":
            success, msg = self.agent.start_roblox(pkg_name)
            self.log_msg(f"Result: {msg}")
        elif action == "stop":
            success, msg = self.agent.stop_roblox(pkg_name)
            self.log_msg(f"Result: {msg}")
        elif action == "config":
            def config_callback(res):
                if res:
                    c_type, c_val = res
                    self.agent.save_config(pkg_name, c_type, c_val)
                    self.log_msg(f"Saved {c_type} config for {pkg_name}")
            self.push_screen(ConfigInput(), config_callback)
            return
        elif action == "inject":
            def inject_callback(cookie: str):
                if cookie:
                    self.log_msg(f"Injecting cookie into {pkg_name}...")
                    self.agent.stop_roblox(pkg_name)
                    success, msg = self.agent.inject_cookie(pkg_name, cookie)
                    self.log_msg(f"Result: {msg}")
                    pkg_control.update_status()
            self.push_screen(CookieInput(), inject_callback)
            return
            
        pkg_control.update_status()

if __name__ == "__main__":
    import logging
    logging.basicConfig(filename='rejoiner.log', level=logging.INFO, 
                        format='%(asctime)s - %(levelname)s - %(message)s')
    app = RejoinerApp()
    app.run()

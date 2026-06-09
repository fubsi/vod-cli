from rich.console import Group
from rich.panel import Panel
from rich.text import Text

from vod_cli.components.menu import render_menu


def render(frame: int) -> Group:
    return Group(
        Panel(
            Text("Twitch", style="bold magenta", justify="center"),
            border_style="magenta",
            padding=(1, 2),
        ),
        render_menu(
            "Was möchtest du tun?",
            [("1", "Suchen"), ("2", "Abos"), ("3", "I'm feeling lucky!")],
            hint="Drücke 1, 2 oder 3 zur Auswahl",
        ),
    )


def on_key(key: str) -> str | None:
    if key == "1":
        return "Suchen"
    if key == "2":
        return "Abos"
    if key == "3":
        return "I'm feeling lucky!"
    return None

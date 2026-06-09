from rich.console import Group

from vod_cli.components.logo import render_logo
from vod_cli.components.menu import render_menu


def render(frame: int) -> Group:
    return Group(
        render_logo(frame),
        render_menu(
            "Bitte wähle eine Plattform:",
            [("1", "YouTube"), ("2", "Twitch")],
            hint="Drücke 1 oder 2 zur Auswahl",
        ),
    )


def on_key(key: str) -> str | None:
    if key == "1":
        return "YouTube"
    if key == "2":
        return "Twitch"
    return None

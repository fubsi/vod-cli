import random
import webbrowser

from vod_cli.components.picker import run_picker
from vod_cli.engine import Engine, NavigatedBack
from vod_cli.twitch import search_channels
from vod_cli.twitch.api import get_followed_live_streams
from vod_cli.windows import start_menu, twitch_menu


def _popout_url(channel: str) -> str:
    return (
        f"https://player.twitch.tv/"
        f"?channel={channel}"
        f"&enableExtensions=true"
        f"&muted=false"
        f"&parent=twitch.tv"
        f"&player=popout"
        f"&quality=auto"
        f"&volume=0.17"
    )


def _twitch_search(engine: Engine, first: int = 20) -> None:
    engine.console.clear()
    engine.console.print("[bold]Twitch-Suche[/bold]\n")
    engine.console.print("[dim]Suchbegriff eingeben (Enter = abbrechen):[/dim] ", end="")
    try:
        query = input().strip()
    except (EOFError, KeyboardInterrupt):
        return
    if not query:
        return

    engine.console.clear()
    engine.console.print(f"[bold]Suche nach:[/bold] [cyan]{query}[/cyan]\n")
    try:
        channels = search_channels(query, first=first)
    except RuntimeError as e:
        engine.console.print(f"[red]Fehler:[/red] {e}")
        return

    live = [ch for ch in channels if ch.is_live]
    if not live:
        engine.console.print("[yellow]Keine live Kanäle gefunden.[/yellow]")
        return

    idx = run_picker(live, engine.console, title="Live-Ergebnisse")
    if idx is None:
        return

    ch = live[idx]
    engine.console.print(f"\n[green]Öffne[/green] [bold]{ch.display_name}[/bold] im Browser...")
    webbrowser.open(_popout_url(ch.broadcaster_login), new=1)


def _twitch_subs(engine: Engine) -> None:
    engine.console.clear()
    engine.console.print("[bold]Twitch-Abos[/bold]\n")
    engine.console.print("  Ermittle live Kanäle aus deinen Abos...")
    try:
        streams = get_followed_live_streams()
    except RuntimeError as e:
        engine.console.print(f"[red]Fehler:[/red] {e}")
        return

    if not streams:
        engine.console.print("[yellow]Keine live Kanäle aus deinen Abos.[/yellow]")
        return

    idx = run_picker(streams, engine.console, title="Live aus deinen Abos")
    if idx is None:
        return

    stream = streams[idx]
    engine.console.print(f"\n[green]Öffne[/green] [bold]{stream.user_name}[/bold] im Browser...")
    webbrowser.open(_popout_url(stream.user_login), new=1)


def _twitch_lucky(engine: Engine) -> None:
    engine.console.clear()
    engine.console.print("[bold]I'm feeling lucky![/bold]\n")
    try:
        channels = search_channels("a", first=20)
    except RuntimeError as e:
        engine.console.print(f"[red]Fehler:[/red] {e}")
        return

    live = [ch for ch in channels if ch.is_live]
    if not live:
        engine.console.print("[yellow]Keine live Kanäle gefunden.[/yellow]")
        return

    ch = random.choice(live)
    engine.console.print(f"[green]Öffne[/green] [bold]{ch.display_name}[/bold] im Browser...")
    webbrowser.open(_popout_url(ch.broadcaster_login), new=1)


def run_app() -> None:
    engine = Engine()

    while True:
        try:
            platform = engine.run(start_menu.render, start_menu.on_key)
        except NavigatedBack:
            engine.console.clear()
            return

        if platform == "Twitch":
            while True:
                try:
                    action = engine.run(twitch_menu.render, twitch_menu.on_key)
                except NavigatedBack:
                    break

                if action == "Suchen":
                    _twitch_search(engine)
                elif action == "Abos":
                    _twitch_subs(engine)
                elif action == "I'm feeling lucky!":
                    _twitch_lucky(engine)

            continue

        if platform:
            engine.console.print(f"\n[bold green]Ausgewählt:[/bold green] {platform}")
            return


if __name__ == "__main__":
    run_app()

import msvcrt

from rich.console import Console
from rich.table import Table


def run_picker(
    items: list,
    console: Console,
    title: str = "",
    page_size: int = 10,
) -> int | None:
    cursor = 0
    offset = 0

    while True:
        console.clear()
        if title:
            console.print(f"[bold]{title}[/bold]\n")

        table = Table(box=None, padding=(0, 1))
        table.add_column("", width=2, no_wrap=True)
        table.add_column("Name", style="bold")
        table.add_column("Game")
        table.add_column("Titel")
        table.add_column("Zuschauer")

        visible = items[offset : offset + page_size]
        for i, item in enumerate(visible):
            idx = offset + i
            prefix = "[bold cyan]▸[/bold cyan]" if idx == cursor else " "
            name = getattr(item, "display_name", getattr(item, "user_name", str(item)))
            game = getattr(item, "game_name", "-")
            titel = getattr(item, "title", "")
            viewers = getattr(item, "viewer_count", None)
            viewer_str = str(viewers) if viewers is not None else "-"
            table.add_row(prefix, name, game or "-", titel, viewer_str)

        if len(items) > page_size:
            total = (len(items) + page_size - 1) // page_size
            current = offset // page_size + 1
            table.caption = f"[dim]Seite {current}/{total} ({len(items)} Einträge)[/dim]"

        console.print(table)

        if cursor == 0 and offset == 0:
            hint = "↑↓ navigieren"
        else:
            hint = ""

        console.print(f"\n[dim]{hint}   Enter auswählen | Strg+C zurück[/dim]")

        key = msvcrt.getwch()
        if key == "\x03":
            return None
        if key == "\r":
            return cursor
        if key == "\xe0":
            ext = msvcrt.getwch()
            if ext == "H":  # UP
                if cursor > 0:
                    cursor -= 1
                    if cursor < offset:
                        offset = cursor
            elif ext == "P":  # DOWN
                if cursor < len(items) - 1:
                    cursor += 1
                    if cursor >= offset + page_size:
                        offset = cursor - page_size + 1

from rich.console import Group
from rich.text import Text


def render_menu(
    title: str,
    options: list[tuple[str, str]],
    hint: str = "",
) -> Group:
    lines: list[object] = [
        Text(""),
        Text(title, style="bold"),
    ]
    for key, label in options:
        lines.append(Text(f"  [{key}] {label}"))
    if hint:
        lines.append(Text(""))
        lines.append(Text(hint, style="dim"))
    return Group(*lines)

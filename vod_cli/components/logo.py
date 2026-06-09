from rich.align import Align
from rich.console import Group
from rich.panel import Panel
from rich.text import Text

LOGO = r"""
 __      __  ______   _____      _____ _      _____ 
 \ \    / / |  __  | |  __ \    / ____| |    |_   _|
  \ \  / /  | |  | | | |  | |  | |    | |      | |  
   \ \/ /   | |  | | | |  | |  | |    | |      | |  
    \  /    | |__| | | |__| |  | |____| |____ _| |_ 
     \/     |______| |_____/    \_____|______|_____|
""".strip("\n")

LOGO_WIDTH = max(len(line) for line in LOGO.split("\n"))

GRADIENT = [
    "bold cyan",
    "cyan",
    "bright_cyan",
    "bold white",
    "bright_blue",
    "blue",
    "bold magenta",
    "bright_magenta",
]


def _logo_text(frame: int) -> Text:
    offset = (frame // 2) % len(GRADIENT)
    result = Text("")
    lines = LOGO.split("\n")
    for li, line in enumerate(lines):
        for ci, ch in enumerate(line):
            si = (ci + offset) % len(GRADIENT)
            result.append(ch, style=GRADIENT[si])
        if li < len(lines) - 1:
            result.append("\n")
    return result


def _star_line(frame: int) -> Text:
    pos = frame % LOGO_WIDTH
    trail_len = min(8, pos)
    before = " " * (pos - trail_len)
    result = Text(before)
    for i in range(trail_len):
        dist = trail_len - i
        if dist <= 2:
            result.append("-", style="dim")
        elif dist <= 4:
            result.append("·", style="dim white")
        else:
            result.append("·", style="bright_black")
    result.append("★", style="bold yellow")
    after = " " * (LOGO_WIDTH - pos - 1)
    result.append(after)
    return result


def render_logo(frame: int = 0) -> Panel:
    return Panel(
        Align.center(
            Group(
                _logo_text(frame),
                Text(""),
                _star_line(frame),
                Text(""),
                Text("Video on Demand Toolkit", style="dim"),
            ),
        ),
        title="[bold magenta]Willkommen[/bold magenta]",
        border_style="bright_blue",
        padding=(1, 2),
    )

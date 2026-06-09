class NavigatedBack(Exception):
    """Ctrl+C pressed — go back one menu level. Top-level caller treats this as exit."""

    def __init__(self, result: str | None = None) -> None:
        self.result = result
        super().__init__()

import time
from collections.abc import Callable
from dataclasses import dataclass, field

from rich.console import Console
from rich.live import Live

from vod_cli.engine._input import InputHandler
from vod_cli.engine.exceptions import NavigatedBack


@dataclass
class Engine:
    console: Console = field(default_factory=Console)
    fps: int = 10

    def run(
        self,
        render: Callable[[int], object],
        on_key: Callable[[str], str | None],
    ) -> str | None:
        input_handler = InputHandler()
        input_handler.start()
        frame = 0
        result: str | None = None

        try:
            with Live(console=self.console, auto_refresh=False, screen=True) as live:
                try:
                    while result is None:
                        key = input_handler.poll()
                        while key is not None:
                            r = on_key(key)
                            if r is not None:
                                result = r
                                break
                            key = input_handler.poll()

                        if result is not None:
                            break

                        live.update(render(frame))
                        live.refresh()
                        frame += 1
                        time.sleep(1 / self.fps)
                except KeyboardInterrupt:
                    raise NavigatedBack(result)
        finally:
            input_handler.stop()

        return result

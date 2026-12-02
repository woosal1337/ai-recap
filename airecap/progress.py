import json
import os
import time
from pathlib import Path
from typing import TextIO

FILE = "progress.js"
STAGES = {
    "read": "Reading your logs",
    "git": "Counting your commits",
    "story": "Drawing your cards",
    "png": "Saving the PNG cards",
    "video": "Making the video",
    "done": "Done",
    "error": "Stopped",
}
FINAL = {"done", "error"}
INTERVAL = 0.2


class Progress:
    def __init__(self, folder: Path, terminal: TextIO) -> None:
        self.path = folder / FILE
        self.terminal = terminal
        self.live = terminal.isatty()
        self.stage = ""
        self.fraction = 0.0
        self.replies = 0
        self.commits = 0
        self.cards = 0
        self.video = ""
        self.written = 0.0

    def update(
        self,
        stage: str,
        fraction: float,
        replies: int | None = None,
        commits: int | None = None,
        cards: int | None = None,
        video: str | None = None,
        message: str = "",
        fix: str = "",
    ) -> None:
        moved = stage != self.stage
        self.stage = stage
        self.fraction = round(min(max(fraction, 0.0), 1.0), 3)
        self.replies = self.replies if replies is None else replies
        self.commits = self.commits if commits is None else commits
        self.cards = self.cards if cards is None else cards
        self.video = self.video if video is None else video
        now = time.monotonic()
        if not (moved or stage in FINAL or now - self.written >= INTERVAL):
            return
        self.written = now
        state = {
            "stage": stage,
            "fraction": self.fraction,
            "replies": self.replies,
            "commits": self.commits,
            "cards": self.cards,
            "video": self.video,
            "message": message,
            "fix": fix,
        }
        temporary = self.path.with_name(FILE + ".tmp")
        temporary.write_text(f"__airecapProgress({json.dumps(state)});\n", "utf-8")
        os.replace(temporary, self.path)
        self.show(moved)

    def fail(self, message: str, fix: str) -> None:
        self.update("error", self.fraction, message=message, fix=fix)

    def show(self, moved: bool) -> None:
        if not self.live:
            if moved:
                print(f"{STAGES[self.stage]} ...", file=self.terminal)
            return
        line = f"{STAGES[self.stage]}  {self.fraction:.0%}"
        if self.replies:
            line += f"  {self.replies:,} replies"
        if self.commits:
            line += f"  {self.commits:,} commits"
        end = "\n" if self.stage in FINAL else ""
        self.terminal.write(f"\r\x1b[2K{line}{end}")
        self.terminal.flush()

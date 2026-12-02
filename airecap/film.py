import base64
import json
import os
import select
import shutil
import subprocess
import tempfile
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event, Lock
from typing import Any

from . import png

FILE = "recap.mp4"
FPS = 30
WORKERS = 4
PATIENCE = 30.0
GRACE = 5.0
LENGTH = "window.__airecapFilm ? window.__airecapFilm.length : 0"
COLORS = "scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=tv"
FAREWELL = json.dumps({"id": 0, "method": "Browser.close"}).encode() + b"\0"


class Browser:
    def __init__(self, chrome: str, address: str) -> None:
        self.process = 0
        self.pending = b""
        self.sent = 0
        self.session = ""
        self.profile = tempfile.TemporaryDirectory()
        commands, self.commands = os.pipe()
        self.answers, answers = os.pipe()
        try:
            self.spawn(chrome, commands, answers)
            target = self.call("Target.createTarget", {"url": address})
            attached = self.call(
                "Target.attachToTarget",
                {"targetId": target.get("targetId"), "flatten": True},
            )
            self.session = str(attached.get("sessionId", ""))
            self.call(
                "Emulation.setDeviceMetricsOverride",
                {
                    "width": 1080,
                    "height": 1920,
                    "deviceScaleFactor": 1,
                    "mobile": False,
                },
            )
        except BaseException:
            self.close()
            raise

    def spawn(self, chrome: str, commands: int, answers: int) -> None:
        ends = [commands, answers]
        try:
            try:
                import fcntl
            except ImportError as error:
                raise OSError("The video step needs macOS or Linux.") from error
            ends.append(fcntl.fcntl(commands, fcntl.F_DUPFD_CLOEXEC, 10))
            ends.append(fcntl.fcntl(answers, fcntl.F_DUPFD_CLOEXEC, 10))
            self.process = os.posix_spawn(
                chrome,
                [
                    chrome,
                    *png.FLAGS,
                    "--remote-debugging-pipe",
                    f"--user-data-dir={self.profile.name}",
                    "about:blank",
                ],
                os.environ,
                file_actions=[
                    (os.POSIX_SPAWN_DUP2, ends[2], 3),
                    (os.POSIX_SPAWN_DUP2, ends[3], 4),
                    (os.POSIX_SPAWN_OPEN, 1, os.devnull, os.O_WRONLY, 0),
                    (os.POSIX_SPAWN_OPEN, 2, os.devnull, os.O_WRONLY, 0),
                ],
            )
        finally:
            for end in ends:
                os.close(end)

    def call(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        self.sent += 1
        message: dict[str, Any] = {"id": self.sent, "method": method, "params": params}
        if self.session:
            message["sessionId"] = self.session
        os.write(self.commands, json.dumps(message).encode() + b"\0")
        while True:
            while b"\0" not in self.pending:
                if not select.select([self.answers], [], [], PATIENCE)[0]:
                    raise OSError(f"The browser did not answer {method}.")
                chunk = os.read(self.answers, 1 << 20)
                if not chunk:
                    raise OSError("The browser closed before it answered.")
                self.pending += chunk
            raw, self.pending = self.pending.split(b"\0", 1)
            try:
                answer = json.loads(raw)
            except ValueError as error:
                raise OSError("The browser sent an answer that is not JSON.") from error
            if not isinstance(answer, dict) or answer.get("id") != self.sent:
                continue
            result = answer.get("result")
            if not isinstance(result, dict):
                raise OSError(f"The browser refused {method}.")
            return result

    def value(self, expression: str) -> Any:
        answer = self.call(
            "Runtime.evaluate", {"expression": expression, "returnByValue": True}
        )
        result = answer.get("result")
        return result.get("value") if isinstance(result, dict) else None

    def close(self) -> None:
        if self.process:
            try:
                os.write(self.commands, FAREWELL)
            except OSError:
                os.kill(self.process, 9)
            deadline = time.monotonic() + GRACE
            while os.waitpid(self.process, os.WNOHANG)[0] == 0:
                if time.monotonic() > deadline:
                    os.kill(self.process, 9)
                    os.waitpid(self.process, 0)
                    break
                time.sleep(0.05)
        os.close(self.commands)
        os.close(self.answers)
        self.profile.cleanup()


def find_ffmpeg() -> str | None:
    return shutil.which("ffmpeg")


def shoot(
    chrome: str,
    address: str,
    worker: int,
    fps: int,
    folder: Path,
    tick: Callable[[int], None],
    stop: Event,
) -> None:
    browser = Browser(chrome, address)
    try:
        deadline = time.monotonic() + PATIENCE
        length = browser.value(LENGTH)
        while not length:
            if stop.is_set():
                return
            if time.monotonic() > deadline:
                raise OSError("The page did not get ready for the video.")
            time.sleep(0.05)
            length = browser.value(LENGTH)
        total = int(length * fps / 1000)
        for index in range(worker, total, WORKERS):
            if stop.is_set():
                return
            browser.value(f"window.__airecapFilm.frame({index * 1000 / fps})")
            shot = browser.call(
                "Page.captureScreenshot",
                {"format": "jpeg", "quality": 95, "optimizeForSpeed": True},
            )
            picture = base64.b64decode(str(shot.get("data", "")))
            if not picture:
                raise OSError("The browser gave an empty frame.")
            (folder / f"{index:05d}.jpg").write_bytes(picture)
            tick(total)
    finally:
        browser.close()


def render(
    chrome: str,
    ffmpeg: str,
    page: Path,
    target: Path,
    tick: Callable[[int, int], None],
    fps: int = FPS,
) -> None:
    address = page.resolve().as_uri() + "#film"
    done = 0
    lock = Lock()
    stop = Event()

    def count(total: int) -> None:
        nonlocal done
        with lock:
            done += 1
            tick(done, total)

    def work(worker: int) -> None:
        try:
            shoot(chrome, address, worker, fps, folder, count, stop)
        except BaseException:
            stop.set()
            raise

    with tempfile.TemporaryDirectory() as scratch:
        folder = Path(scratch)
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            list(pool.map(work, range(WORKERS)))
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-loglevel",
                "error",
                "-framerate",
                str(fps),
                "-i",
                str(folder / "%05d.jpg"),
                "-vf",
                COLORS,
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                "-colorspace",
                "bt709",
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                "-movflags",
                "+faststart",
                str(target),
            ],
            check=True,
            capture_output=True,
            timeout=600,
        )

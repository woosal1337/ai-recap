import shutil
import subprocess
import tempfile
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

NAMES = (
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "chrome",
    "microsoft-edge",
    "brave-browser",
)
APPS = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
)
PLAYWRIGHT = (
    ("Library/Caches/ms-playwright", "chromium-*/chrome-mac*/*.app/Contents/MacOS/*"),
    (".cache/ms-playwright", "chromium-*/chrome-linux*/chrome"),
)
FLAGS = (
    "--headless=new",
    "--disable-gpu",
    "--hide-scrollbars",
    "--no-first-run",
    "--no-default-browser-check",
    "--disable-background-networking",
    "--disable-component-update",
    "--disable-sync",
    "--disable-extensions",
    "--host-resolver-rules=MAP * ~NOTFOUND",
    "--force-device-scale-factor=1",
    "--window-size=1080,1920",
)


def find_chrome(given: str | None) -> str | None:
    if given:
        return given
    for name in NAMES:
        found = shutil.which(name)
        if found:
            return found
    for app in APPS:
        if Path(app).is_file():
            return app
    for folder, pattern in PLAYWRIGHT:
        matches = sorted((Path.home() / folder).glob(pattern))
        if matches:
            return str(matches[-1])
    return None


def shoot(chrome: str, page: Path, target: Path) -> None:
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run(
            [
                chrome,
                *FLAGS,
                f"--user-data-dir={profile}",
                f"--screenshot={target}",
                page.as_uri(),
            ],
            check=True,
            capture_output=True,
            timeout=120,
        )


def render(
    chrome: str,
    pages: dict[str, str],
    folder: Path,
    report: Callable[[int, int], None] | None = None,
) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    for stale in folder.glob("[0-9][0-9]-*.png"):
        stale.unlink()
    with tempfile.TemporaryDirectory() as scratch:
        jobs = []
        for slug, markup in pages.items():
            source = Path(scratch) / f"{slug}.html"
            source.write_text(markup, encoding="utf-8")
            jobs.append((source, folder / f"{slug}.png"))
        with ThreadPoolExecutor(max_workers=4) as pool:
            for done, _ in enumerate(
                pool.map(lambda job: shoot(chrome, *job), jobs), start=1
            ):
                if report:
                    report(done, len(jobs))
    return [target for _, target in jobs]

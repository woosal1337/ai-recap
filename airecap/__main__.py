import argparse
import json
import subprocess
import sys
import webbrowser
from datetime import UTC, date, datetime, tzinfo
from pathlib import Path

from . import cards, claude_code, demo, film, git, page, png, recap
from .claude_code import Reply
from .git import Commit
from .progress import Progress


def arguments(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="airecap",
        description="Make a year-in-review of your AI tool use from local logs.",
    )
    parser.add_argument(
        "--year",
        type=int,
        default=date.today().year,
        help="the calendar year, in local time",
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=claude_code.DEFAULT_ROOT,
        help="the Claude Code projects folder",
    )
    parser.add_argument(
        "--out", type=Path, help="the output folder, ai-recap-YEAR by default"
    )
    parser.add_argument(
        "--show-projects",
        action="store_true",
        help="show project folder names on the cards",
    )
    parser.add_argument(
        "--no-png", action="store_true", help="write the page and recap.json only"
    )
    parser.add_argument(
        "--chrome", help="the path of a Chrome or Chromium binary for the PNG cards"
    )
    parser.add_argument(
        "--no-git",
        action="store_true",
        help="skip the local git history of the repos where AI worked",
    )
    parser.add_argument(
        "--no-open",
        action="store_true",
        help="do not open the page in the browser, for scripts and agents",
    )
    parser.add_argument(
        "--no-video",
        action="store_true",
        help="skip the video of the story",
    )
    parser.add_argument(
        "--demo",
        nargs="?",
        const="full",
        choices=demo.SIZES,
        help="make a recap from built-in data and read no log: full, sparse, or tiny",
    )
    return parser.parse_args(argv)


def open_page(path: Path) -> None:
    try:
        opened = webbrowser.open(path.resolve().as_uri())
    except webbrowser.Error:
        opened = False
    if not opened:
        print(f"Open {path} in a browser to watch the recap.", file=sys.stderr)


def collect(
    options: argparse.Namespace, progress: Progress
) -> tuple[list[Reply], list[Commit], tzinfo | None]:
    if options.demo:
        replies, commits = demo.make(options.demo, options.year)
        progress.update("read", 0.7, replies=len(replies))
        progress.update("git", 0.85, commits=len(commits))
        return replies, commits, UTC
    replies = claude_code.read(
        options.source,
        datetime(options.year, 1, 1).timestamp(),
        lambda done, total, found: progress.update(
            "read", 0.7 * done / total, replies=found
        ),
    )
    if options.no_git:
        return replies, [], None
    commits = git.read(
        {reply.cwd for reply in replies},
        options.year,
        lambda done, total, found: progress.update(
            "git", 0.7 + 0.15 * done / total, commits=found
        ),
    )
    return replies, commits, None


def finish(progress: Progress, index: Path, message: str, fix: str) -> int:
    progress.update("done", 1.0, message=message, fix=fix)
    print(f"{message} {fix}", file=sys.stderr)
    print(index)
    return 0


def record(
    options: argparse.Namespace, chrome: str, out: Path, progress: Progress
) -> tuple[str, str]:
    if options.no_video:
        return "", ""
    ffmpeg = film.find_ffmpeg()
    if ffmpeg is None:
        return (
            "No ffmpeg found, so no video.",
            "Install ffmpeg, then run the command again.",
        )
    target = out / film.FILE
    try:
        film.render(
            chrome,
            ffmpeg,
            out / "index.html",
            target,
            lambda done, total: progress.update(
                "video", 0.9 + 0.08 * done / total, video="making"
            ),
        )
        (out / page.VIDEO).write_text(page.video(target.read_bytes()), "utf-8")
    except (OSError, subprocess.SubprocessError) as error:
        for broken in (target, out / page.VIDEO):
            broken.unlink(missing_ok=True)
        progress.update("video", 0.9, video="")
        print(f"The video failed: {error}", file=sys.stderr)
        return "The video failed.", "Run the command again, or pass --no-video."
    progress.update("video", 1.0, video="ready")
    return "", ""


def make(options: argparse.Namespace, out: Path, progress: Progress) -> int:
    replies, commits, zone = collect(options, progress)
    data = recap.build(replies, options.year, options.show_projects, zone, commits)
    if not data["replies"]:
        message = f"No {claude_code.NAME} replies in {options.year}."
        fix = "Claude Code removes old logs. Check the year, or give the log folder with --source."
        progress.fail(message, fix)
        print(f"{message} {fix}", file=sys.stderr)
        return 1
    made = cards.build(data)
    (out / "recap.json").write_text(json.dumps(data, indent=2) + "\n", "utf-8")
    (out / page.DATA).write_text(page.data(data, made), "utf-8")
    progress.update("story", 0.85)
    index = out / "index.html"
    if options.no_png:
        return finish(
            progress,
            index,
            "The PNG cards were skipped.",
            "Run without --no-png to make them.",
        )
    chrome = png.find_chrome(options.chrome)
    if chrome is None:
        return finish(
            progress,
            index,
            "No Chrome or Chromium found, so no PNG cards.",
            "Give one with --chrome PATH.",
        )
    try:
        shots = png.render(
            chrome,
            {card["slug"]: cards.page(card["slug"], card["html"]) for card in made},
            out / "cards",
            lambda done, total: progress.update("png", 0.85 + 0.05 * done / total),
        )
    except (OSError, subprocess.SubprocessError) as error:
        progress.fail(
            "The PNG cards failed.", "Check the --chrome path, or run with --no-png."
        )
        print(f"The PNG cards failed: {error}", file=sys.stderr)
        return 1
    progress.update("png", 0.9, cards=len(shots))
    message, fix = record(options, chrome, out, progress)
    progress.update("done", 1.0, message=message, fix=fix)
    if message:
        print(f"{message} {fix}", file=sys.stderr)
    print(index)
    for shot in shots:
        print(shot)
    if (out / film.FILE).exists():
        print(out / film.FILE)
    return 0


def main(argv: list[str] | None = None) -> int:
    options = arguments(argv)
    if not options.demo and not options.source.is_dir():
        print(
            f"No log folder at {options.source}. Give the folder with --source.",
            file=sys.stderr,
        )
        return 1
    out: Path = options.out or Path(f"ai-recap-{options.year}")
    out.mkdir(parents=True, exist_ok=True)
    for stale in (page.DATA, page.VIDEO, film.FILE):
        (out / stale).unlink(missing_ok=True)
    progress = Progress(out, sys.stderr)
    progress.update("read", 0.0)
    (out / "index.html").write_text(page.index(options.year), "utf-8")
    if not options.no_open:
        open_page(out / "index.html")
    try:
        return make(options, out, progress)
    except Exception:
        progress.fail(
            "The recap stopped with an error.",
            "Read the message in the terminal, then run the command again.",
        )
        raise


if __name__ == "__main__":
    sys.exit(main())

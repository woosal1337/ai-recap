import argparse
import json
import subprocess
import sys
from datetime import UTC, date, datetime
from pathlib import Path

from . import cards, claude_code, demo, git, png, recap


def arguments(argv: list[str]) -> argparse.Namespace:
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
        "--no-png", action="store_true", help="write the HTML page only"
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
        "--demo",
        nargs="?",
        const="full",
        choices=demo.SIZES,
        help="make a recap from built-in data and read no log: full, sparse, or tiny",
    )
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    options = arguments(argv)
    if not options.demo and not options.source.is_dir():
        print(
            f"No log folder at {options.source}. Give the folder with --source.",
            file=sys.stderr,
        )
        return 1
    out: Path = options.out or Path(f"ai-recap-{options.year}")
    if options.demo:
        replies, commits = demo.make(options.demo, options.year)
        zone = UTC
    else:
        print(
            f"Reading {claude_code.NAME} logs in {options.source} ...", file=sys.stderr
        )
        replies = claude_code.read(
            options.source, datetime(options.year, 1, 1).timestamp()
        )
        commits = (
            []
            if options.no_git
            else git.read({reply.cwd for reply in replies}, options.year)
        )
        zone = None
    data = recap.build(replies, options.year, options.show_projects, zone, commits)
    if not data["replies"]:
        print(f"No {claude_code.NAME} replies in {options.year}.", file=sys.stderr)
        return 1
    pages = cards.build(data)
    out.mkdir(parents=True, exist_ok=True)
    (out / "recap.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    (out / "index.html").write_text(cards.index(data, pages), encoding="utf-8")
    print(out / "index.html")
    if options.no_png:
        return 0
    chrome = png.find_chrome(options.chrome)
    if chrome is None:
        print(
            "No Chrome or Chromium found, so no PNG cards. Give one with --chrome.",
            file=sys.stderr,
        )
        return 0
    try:
        shots = png.render(
            chrome,
            {slug: cards.page(slug, card) for slug, card in pages},
            out / "cards",
        )
    except (OSError, subprocess.SubprocessError) as error:
        print(f"The PNG cards failed: {error}", file=sys.stderr)
        return 1
    for shot in shots:
        print(shot)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

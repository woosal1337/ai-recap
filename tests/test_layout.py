import html
import json
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import UTC
from pathlib import Path

from airecap import cards, demo, png, recap

SCRIPT = Path(__file__).with_name("layout.js")


def measure(chrome: str, size: str) -> list[str]:
    replies, commits = demo.make(size, 2026)
    pages = cards.build(recap.build(replies, 2026, False, UTC, commits))
    body = (
        "".join(card["html"] for card in pages)
        + f"<script>{SCRIPT.read_text()}</script>"
    )
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "layout.html"
        source.write_text(cards.page("layout", body), encoding="utf-8")
        done = subprocess.run(
            [
                chrome,
                *png.FLAGS,
                f"--user-data-dir={folder}/profile",
                "--dump-dom",
                source.as_uri(),
            ],
            capture_output=True,
            text=True,
            timeout=120,
            check=True,
        )
    found = re.search(r'<pre id="layout">(.*?)</pre>', done.stdout, re.DOTALL)
    return (
        json.loads(html.unescape(found[1])) if found else ["The script gave no result."]
    )


class LayoutTest(unittest.TestCase):
    def test_each_demo_size_keeps_the_card_rules(self) -> None:
        chrome = png.find_chrome(None)
        if chrome is None:
            print("Layout test skipped: no Chrome or Chromium.", file=sys.stderr)
            self.skipTest("no Chrome or Chromium")
        for size in demo.SIZES:
            with self.subTest(size=size):
                self.assertEqual(measure(chrome, size), [])

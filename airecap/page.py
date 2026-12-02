import base64
import json
from pathlib import Path
from typing import Any

from . import cards

WEB = Path(__file__).with_name("web")
DATA = "recap-data.js"
VIDEO = "recap-video.js"
GLYPHS = ("doc", "commit", "spark", "save", "open")


def index(year: int) -> str:
    style = cards.STYLE.read_text("utf-8") + (WEB / "page.css").read_text("utf-8")
    worlds = json.dumps([cards.THEMES[name] for name in cards.WORLDS])
    parts = {
        "<style></style>": f"<style>{style}</style>",
        "<script></script>": f"<script>{(WEB / 'page.js').read_text('utf-8')}</script>",
        '<slot name="opening"></slot>': cards.opening(year),
        '<slot name="stopped"></slot>': cards.stopped(year),
        '<slot name="glyphs"></slot>': "".join(cards.icon(name) for name in GLYPHS),
        'data-worlds=""': f"data-worlds='{worlds}'",
    }
    shell = (WEB / "index.html").read_text("utf-8")
    for slot, content in parts.items():
        shell = shell.replace(slot, content, 1)
    return shell


def video(film: bytes) -> str:
    return f'__airecapVideo("{base64.b64encode(film).decode()}");\n'


def data(recap: dict[str, Any], made: list[cards.Card]) -> str:
    return f"__airecapData({json.dumps({'recap': recap, 'cards': made})});\n"

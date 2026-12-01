import json
from pathlib import Path
from typing import Any

from . import cards

WEB = Path(__file__).with_name("web")
DATA = "recap-data.js"


def index() -> str:
    style = cards.STYLE.read_text("utf-8") + (WEB / "page.css").read_text("utf-8")
    script = (WEB / "page.js").read_text("utf-8")
    shell = (WEB / "index.html").read_text("utf-8")
    return shell.replace("<style></style>", f"<style>{style}</style>", 1).replace(
        "<script></script>", f"<script>{script}</script>", 1
    )


def data(recap: dict[str, Any], made: list[cards.Card]) -> str:
    return f"__airecapData({json.dumps({'recap': recap, 'cards': made})});\n"

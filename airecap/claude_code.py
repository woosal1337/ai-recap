import json
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

NAME = "Claude Code"
DEFAULT_ROOT = Path.home() / ".claude" / "projects"
MARKER = b'"assistant"'
EDIT_TOOLS = {"Edit", "MultiEdit", "Write", "NotebookEdit"}


@dataclass
class Reply:
    key: tuple[str, str]
    time: datetime
    model: str
    session: str
    agent: str
    cwd: str
    speed: str
    fresh: int
    write_5m: int
    write_1h: int
    read: int
    output: int
    tools: dict[str, tuple[str, str]] = field(default_factory=dict)


def tool_uses(content: object) -> dict[str, tuple[str, str]]:
    found: dict[str, tuple[str, str]] = {}
    if not isinstance(content, list):
        return found
    for block in content:
        if not isinstance(block, dict) or block.get("type") != "tool_use":
            continue
        tool_id = block.get("id")
        if not tool_id:
            continue
        name = str(block.get("name", ""))
        extension = ""
        given = block.get("input")
        if name in EDIT_TOOLS and isinstance(given, dict):
            path = given.get("file_path") or given.get("notebook_path") or ""
            extension = Path(str(path)).suffix.lower()
        found[str(tool_id)] = (name, extension)
    return found


def count(source: dict[str, object], name: str) -> int:
    value = source.get(name)
    return value if isinstance(value, int) and value > 0 else 0


def parse(line: str) -> Reply | None:
    try:
        record = json.loads(line)
    except json.JSONDecodeError:
        return None
    if not isinstance(record, dict) or record.get("type") != "assistant":
        return None
    message = record.get("message")
    if not isinstance(message, dict):
        return None
    model = str(message.get("model", ""))
    usage = message.get("usage")
    if not model or model.startswith("<") or not isinstance(usage, dict):
        return None
    try:
        time = datetime.fromisoformat(str(record["timestamp"])).astimezone()
    except (KeyError, ValueError):
        return None
    cache = usage.get("cache_creation")
    if isinstance(cache, dict):
        write_5m = count(cache, "ephemeral_5m_input_tokens")
        write_1h = count(cache, "ephemeral_1h_input_tokens")
    else:
        write_5m = count(usage, "cache_creation_input_tokens")
        write_1h = 0
    return Reply(
        key=(
            str(message.get("id") or record.get("uuid") or line),
            str(record.get("requestId", "")),
        ),
        time=time,
        model=model,
        session=str(record.get("sessionId", "")),
        agent=str(record.get("agentId") or "sidechain")
        if record.get("isSidechain")
        else "",
        cwd=str(record.get("cwd", "")),
        speed=str(usage.get("speed") or "standard"),
        fresh=count(usage, "input_tokens"),
        write_5m=write_5m,
        write_1h=write_1h,
        read=count(usage, "cache_read_input_tokens"),
        output=count(usage, "output_tokens"),
        tools=tool_uses(message.get("content")),
    )


def merge(kept: Reply, again: Reply) -> None:
    kept.fresh = max(kept.fresh, again.fresh)
    kept.write_5m = max(kept.write_5m, again.write_5m)
    kept.write_1h = max(kept.write_1h, again.write_1h)
    kept.read = max(kept.read, again.read)
    kept.output = max(kept.output, again.output)
    kept.tools.update(again.tools)


def read(
    root: Path, since: float, report: Callable[[int, int, int], None] | None = None
) -> list[Reply]:
    replies: dict[tuple[str, str], Reply] = {}
    paths = sorted(root.rglob("*.jsonl"))
    for done, path in enumerate(paths, start=1):
        try:
            if path.stat().st_mtime >= since:
                read_file(path, replies)
        except OSError:
            pass
        if report:
            report(done, len(paths), len(replies))
    return list(replies.values())


def read_file(path: Path, replies: dict[tuple[str, str], Reply]) -> None:
    with path.open("rb") as lines:
        for raw in lines:
            if MARKER not in raw:
                continue
            reply = parse(raw.decode("utf-8", errors="replace"))
            if reply is None:
                continue
            if reply.key in replies:
                merge(replies[reply.key], reply)
            else:
                replies[reply.key] = reply

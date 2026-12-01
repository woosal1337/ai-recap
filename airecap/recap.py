from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, tzinfo
from itertools import pairwise
from pathlib import Path
from statistics import median

from . import prices
from .claude_code import EDIT_TOOLS, NAME, Reply
from .git import Commit

GAP_SECONDS = 600
NIGHT_HOURS = {22, 23, 0, 1, 2, 3, 4}
READ_TOOLS = {"Read", "Grep", "Glob", "WebFetch", "WebSearch"}
LANGUAGES = {
    ".py": "Python",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".md": "Markdown",
    ".mdx": "Markdown",
    ".json": "JSON",
    ".jsonc": "JSON",
    ".yaml": "YAML",
    ".yml": "YAML",
    ".toml": "TOML",
    ".css": "CSS",
    ".scss": "CSS",
    ".html": "HTML",
    ".swift": "Swift",
    ".rs": "Rust",
    ".go": "Go",
    ".java": "Java",
    ".kt": "Kotlin",
    ".rb": "Ruby",
    ".php": "PHP",
    ".c": "C",
    ".h": "C",
    ".cpp": "C++",
    ".cc": "C++",
    ".hpp": "C++",
    ".cs": "C#",
    ".sh": "Shell",
    ".zsh": "Shell",
    ".bash": "Shell",
    ".sql": "SQL",
    ".ipynb": "Notebook",
    ".lua": "Lua",
    ".dart": "Dart",
    ".vue": "Vue",
    ".svelte": "Svelte",
}
ARCHETYPES = (
    (
        "conductor",
        "The Conductor",
        "You ran a crew. Most replies came from agents you sent out.",
        0.5,
    ),
    ("night", "The Night Shift", "You did your best work after dark.", 0.35),
    (
        "weekend",
        "The Weekend Builder",
        "Saturdays and Sundays were your build days.",
        0.35,
    ),
    ("long_haul", "The Long Haul", "Your sessions ran long and deep.", 90.0),
    ("scout", "The Scout", "You read far more than you wrote.", 5.0),
)
STEADY = ("steady", "The Steady Hand", "Even, regular work, day after day.")


def model_name(model: str) -> str:
    base = prices.base_model(model)
    parts = base.split("-")
    known = parts[0] == "claude" and parts[1:2] != [] and parts[1].isalpha()
    if known and len(parts) >= 3 and all(part.isdigit() for part in parts[2:]):
        return parts[1].capitalize() + " " + ".".join(parts[2:])
    return "Other model"


def project_name(cwd: str) -> str:
    root = cwd.split("/.claude/worktrees/")[0].rstrip("/")
    if not root or Path(root) == Path.home():
        return "home folder"
    return Path(root).name


def active_minutes(times: list[datetime]) -> float:
    ordered = sorted(times)
    seconds = 0.0
    for before, after in pairwise(ordered):
        gap = (after - before).total_seconds()
        if gap <= GAP_SECONDS:
            seconds += gap
    return seconds / 60


def longest_streak(days: set[date]) -> int:
    best = 0
    for day in days:
        if day - timedelta(days=1) in days:
            continue
        length = 1
        while day + timedelta(days=length) in days:
            length += 1
        best = max(best, length)
    return best


def ranked(
    counts: Counter[str], total: int, names: list[str] | None = None
) -> list[dict[str, object]]:
    rows = []
    for index, (name, count) in enumerate(counts.most_common(5)):
        shown = names[index] if names is not None else name
        rows.append(
            {"name": shown, "count": count, "share": count / total if total else 0.0}
        )
    return rows


def archetype(traits: dict[str, float]) -> dict[str, object]:
    scored = [
        (traits[key] / limit, key, name, line) for key, name, line, limit in ARCHETYPES
    ]
    score, key, name, line = max(scored)
    if score < 1:
        key, name, line = STEADY
    limits = {key: limit for key, _, _, limit in ARCHETYPES}
    return {"key": key, "name": name, "line": line, "traits": traits, "limits": limits}


def shipped(
    commits: list[Commit], year: int, ai_days: set[date], zone: tzinfo | None
) -> dict[str, object] | None:
    local = [(commit, commit.time.astimezone(zone)) for commit in commits]
    chosen = [(commit, moment) for commit, moment in local if moment.year == year]
    if not chosen:
        return None
    days = Counter(moment.date() for _, moment in chosen)
    months = Counter(moment.month for _, moment in chosen)
    weekdays = Counter(moment.weekday() for _, moment in chosen)
    weeks = [0] * 53
    for _, moment in chosen:
        weeks[min((moment.date() - date(year, 1, 1)).days // 7, 52)] += 1
    covered = [
        moment.date()
        for _, moment in chosen
        if ai_days and min(ai_days) <= moment.date() <= max(ai_days)
    ]
    return {
        "commits": len(chosen),
        "repos": len({commit.repo for commit, _ in chosen}),
        "added": sum(commit.added for commit, _ in chosen),
        "removed": sum(commit.removed for commit, _ in chosen),
        "active_days": len(days),
        "longest_streak": longest_streak(set(days)),
        "best_month": months.most_common(1)[0][0],
        "best_weekday": weekdays.most_common(1)[0][0],
        "weeks": weeks,
        "ai_weeks": [
            any(
                date(year, 1, 1) + timedelta(days=week * 7 + offset) in ai_days
                for offset in range(7)
            )
            for week in range(53)
        ],
        "ai_day_share": sum(1 for day in covered if day in ai_days) / len(covered)
        if covered
        else 0.0,
        "ai_coauthored": sum(1 for commit, _ in chosen if commit.ai_coauthor),
    }


def build(
    replies: list[Reply],
    year: int,
    show_projects: bool,
    zone: tzinfo | None = None,
    commits: list[Commit] | None = None,
) -> dict[str, object]:
    local = [(reply, reply.time.astimezone(zone)) for reply in replies]
    chosen = [(reply, moment) for reply, moment in local if moment.year == year]
    tokens = Counter[str]()
    cost = 0.0
    unpriced = 0
    months = [0.0] * 12
    days = Counter[date]()
    hours = [0] * 24
    weekdays = [0] * 7
    models = Counter[str]()
    projects = Counter[str]()
    tools = Counter[str]()
    languages = Counter[str]()
    sessions: dict[str, list[datetime]] = defaultdict(list)
    agents: set[str] = set()
    seen_tools: set[str] = set()
    for reply, moment in chosen:
        tokens["fresh input"] += reply.fresh
        tokens["cache write"] += reply.write_5m + reply.write_1h
        tokens["cache read"] += reply.read
        tokens["output"] += reply.output
        spent = prices.cost(
            reply.model,
            reply.speed,
            reply.fresh,
            reply.write_5m,
            reply.write_1h,
            reply.read,
            reply.output,
        )
        if spent is None:
            unpriced += 1
        else:
            cost += spent
            months[moment.month - 1] += spent
        days[moment.date()] += 1
        hours[moment.hour] += 1
        weekdays[moment.weekday()] += 1
        models[model_name(reply.model)] += 1
        projects[project_name(reply.cwd)] += 1
        if reply.agent:
            agents.add(reply.agent)
        else:
            sessions[reply.session].append(reply.time)
        for tool_id, (name, extension) in reply.tools.items():
            if tool_id in seen_tools:
                continue
            seen_tools.add(tool_id)
            tools["MCP tools" if name.startswith("mcp__") else name] += 1
            if extension:
                languages[LANGUAGES.get(extension, "Other")] += 1
    count = len(chosen)
    session_minutes = [
        active_minutes(times) for times in sessions.values() if len(times) > 1
    ]
    reads = sum(tools[name] for name in READ_TOOLS)
    writes = sum(tools[name] for name in EDIT_TOOLS)
    traits = {
        "conductor": sum(1 for reply, _ in chosen if reply.agent) / count
        if count
        else 0.0,
        "night": sum(hours[hour] for hour in NIGHT_HOURS) / count if count else 0.0,
        "weekend": (weekdays[5] + weekdays[6]) / count if count else 0.0,
        "long_haul": median(session_minutes) if session_minutes else 0.0,
        "scout": reads / writes if writes else float(reads),
    }
    busiest = max(days.items(), key=lambda item: (item[1], item[0]), default=None)
    hidden = [f"Project {index}" for index in range(1, 6)]
    return {
        "year": year,
        "source": NAME,
        "first_day": min(days).isoformat() if days else None,
        "last_day": max(days).isoformat() if days else None,
        "prices_as_of": prices.AS_OF,
        "prices_source": prices.SOURCE,
        "replies": count,
        "sessions": len(sessions),
        "subagents": len(agents),
        "project_count": len(projects),
        "tokens": dict(tokens) | {"total": sum(tokens.values())},
        "cost": round(cost, 2),
        "unpriced_replies": unpriced,
        "months": [round(value, 2) for value in months],
        "days": {day.isoformat(): total for day, total in sorted(days.items())},
        "active_days": len(days),
        "longest_streak": longest_streak(set(days)),
        "busiest_day": {"date": busiest[0].isoformat(), "replies": busiest[1]}
        if busiest
        else None,
        "hours": hours,
        "weekdays": weekdays,
        "ai_minutes": round(active_minutes([reply.time for reply, _ in chosen])),
        "models": ranked(models, count),
        "model_count": len(models),
        "projects": ranked(projects, count, None if show_projects else hidden),
        "projects_shown": show_projects,
        "tool_calls": sum(tools.values()),
        "tools": ranked(tools, sum(tools.values())),
        "languages": ranked(languages, sum(languages.values())),
        "archetype": archetype(traits),
        "git": shipped(commits or [], year, set(days), zone),
    }

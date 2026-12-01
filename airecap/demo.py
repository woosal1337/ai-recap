import random
from datetime import UTC, date, datetime, timedelta
from itertools import accumulate

from .claude_code import EDIT_TOOLS, Reply
from .git import Commit

SIZES = ("full", "sparse", "tiny")
SEED = 2026
Table = tuple[tuple[str, ...], tuple[int, ...]]


def table(*rows: tuple[str, int]) -> Table:
    return tuple(name for name, _ in rows), tuple(accumulate(w for _, w in rows))


MODELS = table(
    ("claude-opus-5-5", 61),
    ("claude-sonnet-5-5", 19),
    ("claude-fable-5-2", 11),
    ("claude-haiku-5-5", 7),
    ("claude-opus-5", 2),
)
TOOLS = table(
    ("Bash", 28),
    ("Read", 27),
    ("Edit", 15),
    ("Grep", 10),
    ("Glob", 6),
    ("Write", 5),
    ("mcp__docs__search", 4),
    ("Agent", 3),
    ("WebFetch", 2),
)
EXTENSIONS = table(
    (".ts", 31),
    (".py", 24),
    (".md", 17),
    (".tsx", 11),
    (".json", 7),
    (".css", 6),
    (".rs", 4),
)
PROJECTS = table(
    ("atlas", 34),
    ("harbor", 22),
    ("lumen", 15),
    ("orbit", 11),
    ("quill", 8),
    ("sprout", 6),
    ("tundra", 4),
)
DAY_HOURS = (3, 2, 1, 0, 0, 0, 1, 2, 5, 9, 11, 10, 6, 8, 10, 10, 9, 7, 5, 5, 6, 7, 6, 4)
NIGHT_HOURS = (9, 8, 6, 3, 1, 0, 0, 1, 2, 3, 4, 4, 3, 3, 4, 4, 4, 4, 4, 5, 7, 9, 11, 10)
HOURS = {
    size: table(*((str(hour), weight) for hour, weight in enumerate(weights)))
    for size, weights in (
        ("full", DAY_HOURS),
        ("sparse", NIGHT_HOURS),
        ("tiny", DAY_HOURS),
    )
}
AGENT_SHARE = {"full": 0.62, "sparse": 0.22, "tiny": 0.0}


def pick(rng: random.Random, choices: Table) -> str:
    names, weights = choices
    return rng.choices(names, cum_weights=weights)[0]


def moment(rng: random.Random, day: date, hours: Table) -> datetime:
    return datetime(day.year, day.month, day.day, tzinfo=UTC) + timedelta(
        hours=int(pick(rng, hours)), minutes=rng.randrange(60)
    )


def volumes(size: str, year: int, rng: random.Random) -> list[tuple[date, int]]:
    if size == "tiny":
        return [(date(year, 11, 20), 3)]
    if size == "sparse":
        start, end, scale = date(year, 10, 15), date(year, 12, 2), 820
    else:
        start, end, scale = date(year, 1, 1), date(year, 12, 31), 130
    span = (end - start).days
    found = []
    for offset in range(span + 1):
        day = start + timedelta(days=offset)
        if rng.random() < (0.86 if day.weekday() < 5 else 0.42):
            growth = 0.45 + 1.1 * offset / max(span, 1)
            found.append((day, max(1, int(scale * growth * rng.uniform(0.3, 1.7)))))
    return found


def replies(size: str, year: int, rng: random.Random) -> list[Reply]:
    made: list[Reply] = []
    for day, count in volumes(size, year, rng):
        sessions = 1 if size == "tiny" else min(8, count // 140 + rng.randint(1, 3))
        for _ in range(sessions):
            session = f"session-{len(made)}"
            cwd = f"/demo/{pick(rng, PROJECTS)}"
            time = moment(rng, day, HOURS[size])
            agent = ""
            for step in range(max(1, count // sessions)):
                time += timedelta(
                    seconds=rng.randint(900, 2400)
                    if rng.random() < 0.03
                    else rng.randint(8, 95)
                )
                if step % 24 == 0:
                    agent = (
                        f"{session}-{step}" if rng.random() < AGENT_SHARE[size] else ""
                    )
                model = pick(rng, MODELS)
                tools = {}
                if rng.random() < 0.62:
                    name = pick(rng, TOOLS)
                    extension = pick(rng, EXTENSIONS) if name in EDIT_TOOLS else ""
                    tools[f"tool-{len(made)}"] = (name, extension)
                made.append(
                    Reply(
                        key=(f"message-{len(made)}", f"request-{len(made)}"),
                        time=time,
                        model=model,
                        session=session,
                        agent=agent,
                        cwd=cwd,
                        speed="fast"
                        if model == "claude-opus-5-5" and rng.random() < 0.04
                        else "standard",
                        fresh=rng.randint(3, 400),
                        write_5m=rng.randint(0, 6000),
                        write_1h=rng.randint(0, 12000) if rng.random() < 0.4 else 0,
                        read=rng.randint(20_000, 180_000),
                        output=20 + int(rng.expovariate(1 / 700)),
                        tools=tools,
                    )
                )
    return made


def commits(
    size: str, year: int, rng: random.Random, ai_days: set[date]
) -> list[Commit]:
    if size == "tiny":
        return []
    start = date(year, 1, 1) if size == "full" else date(year, 9, 1)
    end = date(year, 12, 31) if size == "full" else date(year, 12, 2)
    made: list[Commit] = []
    for offset in range((end - start).days + 1):
        day = start + timedelta(days=offset)
        worked = day in ai_days
        if rng.random() < (0.78 if worked else 0.16):
            for _ in range(rng.randint(1, 9 if worked else 3)):
                made.append(
                    Commit(
                        sha=f"{len(made):040x}",
                        time=moment(rng, day, HOURS[size]),
                        repo=pick(rng, PROJECTS),
                        added=int(rng.expovariate(1 / 160)),
                        removed=int(rng.expovariate(1 / 60)),
                        ai_coauthor=rng.random() < 0.06,
                    )
                )
    return made


def make(size: str, year: int) -> tuple[list[Reply], list[Commit]]:
    rng = random.Random(f"{SEED}-{size}-{year}")
    made = replies(size, year, rng)
    return made, commits(size, year, rng, {reply.time.date() for reply in made})

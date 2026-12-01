import html
import json
from collections.abc import Sequence
from datetime import date, timedelta
from pathlib import Path
from typing import Any

STYLE = Path(__file__).with_name("cards.css")
PRODUCT = "AI Recap"
MONTH_LETTERS = "JFMAMJJASOND"
MONTH_NAMES = (
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
)
WEEKDAY_LETTERS = "MTWTFSS"
WEEKDAYS = (
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
)
NOVEL_TOKENS = 120_000
DASH = "—"
TRAITS = {
    "conductor": ("Agent share", "{:.0%}"),
    "night": ("Night share, 22–05", "{:.0%}"),
    "weekend": ("Weekend share", "{:.0%}"),
    "long_haul": ("Median session", "{:.0f} min"),
    "scout": ("Reads per edit", "{:.1f}"),
}
UNITS = ((1e3, "K"), (1e6, "M"), (1e9, "B"), (1e12, "T"))

Recap = dict[str, Any]


def esc(value: object) -> str:
    return html.escape(str(value))


def compact(number: float) -> str:
    if abs(number) < 999.5:
        return f"{number:,.0f}"
    text = ""
    for size, suffix in UNITS:
        value = number / size
        digits = 0 if abs(value) >= 99.95 else 1 if abs(value) >= 9.995 else 2
        text = f"{value:.{digits}f}"
        if digits:
            text = text.rstrip("0").rstrip(".")
        text += suffix
        if abs(float(text[:-1])) < 1000:
            break
    return text


def short_date(day: str | None) -> str:
    if not day:
        return DASH
    parsed = date.fromisoformat(day)
    return f"{parsed.day} {parsed:%b}"


def hero_size(text: str, largest: int = 300) -> int:
    return int(min(largest, 888 / (0.58 * max(len(text), 1))))


def head(kicker: str, hero: str, unit: str, size: int | None = None) -> str:
    pixels = size or hero_size(hero)
    return (
        f'<div class="kicker">{esc(kicker)}</div>'
        f'<div class="hero" style="font-size:{pixels}px">{esc(hero)}</div>'
        f'<div class="unit">{esc(unit)}</div>'
    )


def bars(
    values: list[float], labels: Sequence[str], titles: list[str], sparse: bool = False
) -> str:
    top = max(values, default=0) or 1
    peak = values.index(max(values)) if any(values) else -1
    columns = "".join(
        f'<div class="bar{" peak" if index == peak else ""}" style="height:{value / top * 100:.2f}%" '
        f'title="{esc(titles[index])}"></div>'
        for index, value in enumerate(values)
    )
    ticks = "".join(f"<span>{esc(label)}</span>" for label in labels)
    return (
        f'<div class="chart"><div class="bars">{columns}</div>'
        f'<div class="ticks{" sparse" if sparse else ""}">{ticks}</div></div>'
    )


def ranked_rows(items: list[dict[str, Any]]) -> str:
    rows = []
    for index, item in enumerate(items, start=1):
        share = item["share"]
        rows.append(
            '<div class="row"><div class="row-head">'
            f'<span class="rank">{index:02d}</span><span class="name">{esc(item["name"])}</span>'
            f'<span class="figure">{esc(item.get("figure") or percent(share))}</span></div>'
            f'<div class="track"><div class="fill" style="width:{max(share * 100, 1):.2f}%"></div></div></div>'
        )
    return f'<div class="chart rows">{"".join(rows)}</div>'


def percent(share: float) -> str:
    return "<1%" if 0 < share < 0.005 else f"{share:.0%}"


def facts(pairs: list[tuple[str, str]]) -> str:
    cells = "".join(
        f'<div class="fact"><span>{esc(label)}</span><strong>{esc(value)}</strong></div>'
        for label, value in pairs
    )
    return f'<div class="facts">{cells}</div>'


def levels(counts: list[int]) -> list[int]:
    ordered = sorted(counts)
    if not ordered:
        return []
    return [ordered[int(len(ordered) * share)] for share in (0.25, 0.5, 0.75)]


def calendar(
    year: int, days: dict[str, int], first: str | None, last: str | None
) -> str:
    steps = levels(list(days.values()))
    start = date.fromisoformat(first) if first else date(year, 12, 31)
    end = date.fromisoformat(last) if last else date(year, 1, 1)
    months = []
    for month in range(1, 13):
        day = date(year, month, 1)
        cells = ['<i class="day blank"></i>'] * day.weekday()
        while day.month == month:
            count = days.get(day.isoformat(), 0)
            if day < start or day > end:
                style = "none"
            elif count == 0:
                style = ""
            else:
                style = f"l{1 + sum(count > step for step in steps)}"
            cells.append(
                f'<i class="day {style}" title="{day.isoformat()}: {count:,} replies"></i>'
            )
            day += timedelta(days=1)
        months.append(
            f'<div class="month"><b>{MONTH_NAMES[month - 1]}</b><div class="days">{"".join(cells)}</div></div>'
        )
    legend = (
        '<div class="legend"><span>less</span>'
        + "".join(
            f'<i class="day {style}"></i>' for style in ("", "l1", "l2", "l3", "l4")
        )
        + '<span>more</span><span class="gap"></span><i class="day none"></i><span>no logs</span></div>'
    )
    return (
        f'<div class="chart"><div class="months">{"".join(months)}</div>{legend}</div>'
    )


def meters(traits: dict[str, float], limits: dict[str, float]) -> str:
    rows = []
    for key, (label, shape) in TRAITS.items():
        value = traits.get(key, 0.0)
        width = min(value / limits[key] / 2, 1) * 100
        rows.append(
            '<div class="row"><div class="row-head">'
            f'<span class="name">{esc(label)}</span><span class="figure">{esc(shape.format(value))}</span></div>'
            f'<div class="track meter"><div class="fill" style="width:{max(width, 1):.2f}%"></div><i class="mark"></i></div></div>'
        )
    return f'<div class="chart rows">{"".join(rows)}</div>'


def peak_hour(hours: list[int]) -> str:
    return f"{hours.index(max(hours)):02d}:00" if any(hours) else DASH


def first_name(items: list[dict[str, Any]]) -> str:
    return str(items[0]["name"]) if items else DASH


def build(recap: Recap) -> list[tuple[str, str]]:
    year: int = recap["year"]
    tokens: dict[str, int] = recap["tokens"]
    hours: list[int] = recap["hours"]
    weekdays: list[int] = recap["weekdays"]
    months: list[float] = recap["months"]
    models: list[dict[str, Any]] = recap["models"]
    tools: list[dict[str, Any]] = recap["tools"]
    languages: list[dict[str, Any]] = recap["languages"]
    days: dict[str, int] = recap["days"]
    kind: dict[str, Any] = recap["archetype"]
    busiest: dict[str, Any] = recap["busiest_day"] or {}
    first: str | None = recap["first_day"]
    last: str | None = recap["last_day"]
    replies: int = recap["replies"]
    minutes: int = recap["ai_minutes"]
    cost: float = recap["cost"]
    covered = {date.fromisoformat(day).month for day in days}
    spend = f"${cost:,.0f}" if replies > recap["unpriced_replies"] else DASH
    unpriced = (
        f" Replies on a model without a price: {recap['unpriced_replies']:,}. The spend leaves them out."
        if recap["unpriced_replies"]
        else ""
    )
    weekday_peak = WEEKDAYS[weekdays.index(max(weekdays))] if any(weekdays) else DASH
    token_rows = [
        {
            "name": name.capitalize(),
            "share": value / tokens["total"] if tokens["total"] else 0.0,
            "figure": compact(value),
        }
        for name, value in sorted(
            ((k, v) for k, v in tokens.items() if k != "total"),
            key=lambda pair: -pair[1],
        )
    ]
    span = f"{short_date(first)} – {short_date(last)}"
    coverage = "".join(
        f'<i class="{"on" if month in covered else ""}"></i>' for month in range(1, 13)
    )
    month_ticks = "".join(f"<span>{letter}</span>" for letter in MONTH_LETTERS)
    sections = [
        (
            "cover",
            head(
                "Year in review",
                str(year),
                "Your year with AI, read from your own logs.",
                360,
            )
            + f'<div class="lede">{len(days)} active days, {recap["sessions"]:,} sessions, {replies:,} replies.</div>'
            + f'<div class="coverage">{coverage}</div><div class="ticks">{month_ticks}</div>'
            + '<div class="note">Lit months hold logs. Older logs can be gone: Claude Code removes old transcripts.</div>',
        ),
        (
            "time",
            head("Time with AI", f"{minutes:,}", "minutes with an agent at work")
            + f'<div class="lede">That is {minutes / 60:,.0f} hours. {weekday_peak} was your busiest day of the week.</div>'
            + bars(
                [float(value) for value in weekdays],
                WEEKDAY_LETTERS,
                [f"{WEEKDAYS[i]}: {v:,} replies" for i, v in enumerate(weekdays)],
            ),
        ),
        (
            "tokens",
            head("Tokens", compact(tokens["total"]), "tokens through the models")
            + f'<div class="lede">The models wrote {compact(tokens["output"])} tokens for you, about {tokens["output"] / NOVEL_TOKENS:,.0f} novels.</div>'
            + ranked_rows(token_rows),
        ),
        (
            "spend",
            head("Estimated spend", spend, "at public API list prices")
            + bars(
                months,
                MONTH_LETTERS,
                [
                    f"{name}: ${value:,.0f}"
                    for name, value in zip(MONTH_NAMES, months, strict=True)
                ],
            )
            + f'<div class="note">An estimate from token counts and the API prices of {esc(recap["prices_as_of"])}. A subscription bills differently.{esc(unpriced)}</div>',
        ),
        (
            "days",
            head("Active days", f"{len(days)}", f"days with AI in {year}", 240)
            + calendar(year, days, first, last)
            + facts(
                [
                    ("Longest streak", f"{recap['longest_streak']} days"),
                    ("Busiest day", short_date(busiest.get("date"))),
                ]
            ),
        ),
        (
            "hours",
            head("Peak hour", peak_hour(hours), "your busiest hour of the day")
            + f'<div class="lede">{kind["traits"]["night"]:.0%} of your replies came between 22:00 and 05:00.</div>'
            + bars(
                [float(value) for value in hours],
                ["00", "06", "12", "18"],
                [f"{h:02d}:00: {v:,} replies" for h, v in enumerate(hours)],
                sparse=True,
            ),
        ),
        (
            "models",
            head(
                "Top model",
                first_name(models),
                f"{models[0]['share'] if models else 0:.0%} of replies",
                200,
            )
            + ranked_rows(models),
        ),
        (
            "projects",
            head("Projects", f"{recap['project_count']:,}", "projects with AI at work")
            + ranked_rows(recap["projects"])
            + (
                ""
                if recap["projects_shown"]
                else '<div class="note">Names hidden. Run with --show-projects to show them.</div>'
            ),
        ),
        (
            "tools",
            head(
                "Top tool",
                first_name(tools),
                f"{recap['tool_calls']:,} tool calls in all",
                220,
            )
            + ranked_rows(tools),
        ),
        (
            "languages",
            head("Top language", first_name(languages), "by file edits", 200)
            + ranked_rows(languages),
        ),
        (
            "type",
            head("Your AI type", kind["name"], kind["line"], 150)
            + meters(kind["traits"], kind["limits"])
            + '<div class="note">The white tick marks the line for each type.</div>',
        ),
        (
            "summary",
            head(
                f"{year} in one card",
                kind["name"],
                f"{span}, from {recap['source']} logs",
                120,
            )
            + facts(
                [
                    ("Minutes with AI", f"{minutes:,}"),
                    ("Tokens", compact(tokens["total"])),
                    ("Est. spend", spend),
                    ("Active days", f"{len(days)}"),
                    ("Sessions", f"{recap['sessions']:,}"),
                    ("Longest streak", f"{recap['longest_streak']} days"),
                    ("Top model", first_name(models)),
                    ("Top language", first_name(languages)),
                    ("Top tool", first_name(tools)),
                    ("Peak hour", peak_hour(hours)),
                ]
            ),
        ),
    ]
    foot = f'<div class="foot"><span>{esc(recap["source"])} · {esc(span)}</span><span>made locally</span></div>'
    return [
        (
            f"{number:02d}-{slug}",
            (
                f'<section class="card"><div class="top"><span>{PRODUCT} {year}</span>'
                f"<span>{number:02d} / {len(sections):02d}</span></div>{body}{foot}</section>"
            ),
        )
        for number, (slug, body) in enumerate(sections, start=1)
    ]


def page(title: str, body: str) -> str:
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{esc(title)}</title><style>{STYLE.read_text()}</style></head><body>{body}</body></html>"
    )


def index(recap: Recap, cards: list[tuple[str, str]]) -> str:
    figures = "".join(
        f'<figure aria-label="{esc(slug)}">{card}</figure>' for slug, card in cards
    )
    data = {key: value for key, value in recap.items() if key != "days"}
    body = (
        f'<main class="index"><h1>{PRODUCT} {esc(recap["year"])}</h1>'
        "<p>Made on this machine from local logs. Nothing left the machine. "
        "The PNG files in the cards folder are the share cards. The spend is an estimate at API list prices.</p>"
        f'<div class="grid">{figures}</div>'
        f"<details><summary>Data</summary><pre>{esc(json.dumps(data, indent=2))}</pre></details></main>"
    )
    return page(f"{PRODUCT} {recap['year']}", body)

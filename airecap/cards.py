import html
from collections.abc import Sequence
from datetime import date, timedelta
from math import ceil, cos, floor, pi, sin, sqrt
from pathlib import Path
from typing import Any

from . import HOME

STYLE = Path(__file__).with_name("cards.css")
PRODUCT = "AI Recap"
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
MONTH_LETTERS = "JFMAMJJASOND"
MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)
NOVEL_TOKENS = 120_000
MOST_SPINES = 1008
SHELVES = 11
SPINE_UNITS = tuple(
    digit * 10.0**power for power in range(-1, 10) for digit in (1, 2, 5)
)
FRACTIONS = {0.1: "a tenth of a novel", 0.2: "a fifth of a novel", 0.5: "half a novel"}
DASH = "—"
UNITS = ((1e3, "K"), (1e6, "M"), (1e9, "B"), (1e12, "T"))
THEMES = {
    "cover": ("#15130f", "#ffbe5c", "#ddd0bb"),
    "time": ("#0e3536", "#6fe0d2", "#b4d8d3"),
    "tokens": ("#1b1c47", "#a3abff", "#c4c7f0"),
    "spend": ("#3a1810", "#ff9b6e", "#efc6b4"),
    "days": ("#1e2a10", "#c8e86e", "#d3deb6"),
    "hours": ("#0f1433", "#ffd36b", "#c1c6e8"),
    "models": ("#2b1334", "#e6a0ff", "#dcc3e5"),
    "projects": ("#1c2832", "#90d0ff", "#c3d3dd"),
    "shipped": ("#33111f", "#ff7aa8", "#ecc0cf"),
    "tools": ("#31190a", "#ffb56d", "#ebcaae"),
    "languages": ("#0b2b3c", "#78d6ff", "#b9d8e6"),
    "summary": ("#111214", "#ffbe5c", "#c9c6bf"),
}
STOPPED = ("#1d1d1f", "#ff8a73", "#cfc9c4")
WORLDS = (
    "time",
    "tokens",
    "spend",
    "days",
    "hours",
    "models",
    "projects",
    "shipped",
    "tools",
    "languages",
    "cover",
)
TYPE_THEMES = {
    "conductor": ("#24163d", "#b9a2ff", "#d2c8ec"),
    "night": ("#0c1330", "#8fb0ff", "#c2cbe9"),
    "weekend": ("#3a210d", "#ffb067", "#ecccb0"),
    "long_haul": ("#0e2e27", "#6ee0b8", "#b5d9cc"),
    "scout": ("#13293a", "#7cc8ff", "#bdd4e3"),
    "steady": ("#222324", "#e8e2d6", "#c9c6bf"),
}
TRAITS = {
    "conductor": ("Agents", "{:.0%}"),
    "night": ("Night", "{:.0%}"),
    "weekend": ("Weekend", "{:.0%}"),
    "long_haul": ("Session", "{:.0f} min"),
    "scout": ("Reads per edit", "{:.1f}"),
}
ICONS = {
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "hex": '<path d="M12 2l8.5 5v10L12 22l-8.5-5V7z"/>',
    "coin": '<circle cx="12" cy="12" r="9"/><path d="M15 9.5c-.5-1-1.6-1.5-3-1.5-1.7 0-3 .8-3 2s1.3 1.7 3 2 3 .8 3 2-1.3 2-3 2c-1.4 0-2.5-.5-3-1.5M12 6v2M12 16v2"/>',
    "flame": '<path d="M12 22c4 0 7-2.7 7-6.5 0-3.6-2.6-5.7-4-8.5-.8 1.8-1.8 3-3.5 3.5C12 7 11 4.5 9 2c0 3.8-4 6.6-4 11 0 5 3 9 7 9z"/>',
    "moon": '<path d="M20 14.5A8.5 8.5 0 1 1 9.5 4a7 7 0 0 0 10.5 10.5z"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "chip": '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
    "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "terminal": '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M7 9l3 3-3 3M13 15h4"/>',
    "doc": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 13h6M9 17h6"/>',
    "commit": '<circle cx="12" cy="12" r="3.5"/><path d="M3 12h5.5M15.5 12H21"/>',
    "save": '<path d="M12 4.5v11M7 11l5 5 5-5M5.5 19.5h13"/>',
    "open": '<path d="M9 6h9v9M18 6L6.5 17.5"/>',
    "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 7.5v5.5M12 16.5v.01"/>',
    "spark": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5L18 18M6 18l2.5-2.5M15.5 8.5L18 6"/>',
}

Recap = dict[str, Any]
Card = dict[str, str]
Theme = tuple[str, str, str]
Box = tuple[float, float, float, float]


def esc(value: object) -> str:
    return html.escape(str(value))


def compact(number: float) -> str:
    if abs(number) < 999.5:
        return f"{number:,.0f}"
    shown = ""
    for size, suffix in UNITS:
        value = number / size
        digits = 0 if abs(value) >= 99.95 else 1 if abs(value) >= 9.995 else 2
        shown = f"{value:.{digits}f}"
        if digits:
            shown = shown.rstrip("0").rstrip(".")
        shown += suffix
        if abs(float(shown[:-1])) < 1000:
            break
    return shown


def many(number: int, one: str, other: str = "") -> str:
    return f"{number:,} {one if number == 1 else other or one + 's'}"


def money(value: float) -> str:
    return f"${value:,.0f}" if value >= 100 else f"${value:,.2f}"


def hours_line(minutes: int) -> str:
    if minutes >= 90:
        return f"<b>{many(round(minutes / 60), 'hour')}</b>"
    return "<b>about an hour</b>" if minutes >= 45 else "<b>under an hour</b>"


def percent(share: float) -> str:
    return "<1%" if 0 < share < 0.005 else f"{share:.0%}"


def short_date(day: str | None) -> str:
    if not day:
        return DASH
    parsed = date.fromisoformat(day)
    return f"{parsed.day} {parsed:%b}"


def clip(words: str, most: int) -> str:
    return words if len(words) <= most else words[: most - 1] + "…"


def glyph(name: str) -> str:
    return (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" '
        f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'
    )


def icon(name: str) -> str:
    return f'<span class="ico">{glyph(name)}</span>'


def lead(name: str, value: str) -> str:
    return f'<span class="val">{icon(name)}<b>{value}</b></span>'


def svg(body: str, height: int = 1000, fade: bool = False, top: int = 0) -> str:
    kind = "art fade" if fade else "art"
    return (
        f'<svg class="{kind}" viewBox="0 {top} 1080 {height}" width="1080" '
        f'height="{height}">{body}</svg>'
    )


def text(x: float, y: float, words: str, size: int, fill: str, extra: str = "") -> str:
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" {extra}>{esc(words)}</text>'


def ray(cx: float, cy: float, angle: float, start: float, end: float) -> str:
    return (
        f'x1="{cx + start * sin(angle):.1f}" y1="{cy - start * cos(angle):.1f}" '
        f'x2="{cx + end * sin(angle):.1f}" y2="{cy - end * cos(angle):.1f}"'
    )


def year_ring(
    year: int, days: dict[str, int], first: str | None, last: str | None, theme: Theme
) -> str:
    _, accent, tint = theme
    cx, cy, inner, span = 540, 470, 200, 230
    peak = max(days.values(), default=0) or 1
    start = date(year, 1, 1)
    total = (date(year + 1, 1, 1) - start).days
    begin = date.fromisoformat(first) if first else start
    end = date.fromisoformat(last) if last else start
    marks = []
    for index in range(total):
        day = start + timedelta(days=index)
        count = days.get(day.isoformat(), 0)
        if count:
            length, color, opacity = 26 + span * sqrt(count / peak), accent, 1.0
        elif begin <= day <= end:
            length, color, opacity = 26, tint, 0.5
        else:
            length, color, opacity = 26, tint, 0.2
        marks.append(
            f'<line {ray(cx, cy, 2 * pi * index / total, inner, inner + length)} stroke="{color}" '
            f'stroke-opacity="{opacity}" stroke-width="2.4" stroke-linecap="round"/>'
        )
    for month in range(12):
        angle = 2 * pi * (month + 0.5) / 12
        x, y = cx + (inner - 46) * sin(angle), cy - (inner - 46) * cos(angle) + 11
        marks.append(
            text(
                x,
                y,
                MONTH_LETTERS[month],
                32,
                tint,
                'text-anchor="middle" fill-opacity="0.6"',
            )
        )
    marks.append(
        text(
            cx,
            cy + 34,
            str(year),
            96,
            "#fff",
            'text-anchor="middle" font-weight="800" letter-spacing="-3"',
        )
    )
    return svg("".join(marks), 940)


def bar(x: float, width: float, base: float, height: float, fill: str) -> str:
    top, radius = base - height, min(width / 2, 16, height)
    return (
        f'<path d="M{x:.1f},{base:.1f}V{top + radius:.1f}'
        f"A{radius:.1f},{radius:.1f} 0 0 1 {x + radius:.1f},{top:.1f}"
        f"H{x + width - radius:.1f}"
        f"A{radius:.1f},{radius:.1f} 0 0 1 {x + width:.1f},{top + radius:.1f}"
        f'V{base:.1f}Z" {fill}/>'
    )


def columns(
    values: list[float],
    labels: Sequence[str],
    peak_label: str,
    theme: Theme,
    marks: list[bool] | None = None,
    ticks: list[tuple[float, str]] | None = None,
    top: int = 240,
) -> str:
    _, accent, tint = theme
    left, right, base = 72, 1008, 880
    gap = 20 if len(values) <= 7 else 12 if len(values) <= 12 else 5
    width = (right - left - gap * (len(values) - 1)) / len(values)
    most = max(values, default=0) or 1
    peak = values.index(max(values)) if any(values) else -1
    parts = []
    for index, value in enumerate(values):
        height = max((base - top) * value / most, 8)
        x = left + index * (width + gap)
        lit = marks[index] if marks is not None else index == peak
        fill = f'fill="{accent}"' if lit else f'fill="{tint}" fill-opacity="0.26"'
        parts.append(bar(x, width, base, height, fill))
        if ticks is None:
            parts.append(
                text(
                    x + width / 2,
                    base + 56,
                    labels[index],
                    32,
                    tint,
                    'text-anchor="middle" fill-opacity="0.75"',
                )
            )
        if index == peak:
            half = len(peak_label) * 0.3 * 44
            parts.append(
                text(
                    min(max(x + width / 2, left + half), right - half),
                    base - height - 26,
                    peak_label,
                    44,
                    "#fff",
                    'text-anchor="middle" font-weight="700"',
                )
            )
    for position, label in ticks or []:
        parts.append(
            text(
                left + position * (width + gap),
                base + 56,
                label,
                32,
                tint,
                'fill-opacity="0.75"',
            )
        )
    return svg("".join(parts), fade=True)


def spine_unit(novels: float) -> float:
    return next(unit for unit in SPINE_UNITS if novels / unit <= MOST_SPINES)


def book_wall(novels: float, theme: Theme) -> str:
    _, accent, tint = theme
    spines = ceil(novels / spine_unit(novels))
    count = max(ceil(spines / SHELVES), 40)
    rows = ceil(spines / count)
    pitch, shelf = 936 / count, 66
    top = 190 + (SHELVES - rows) * shelf
    width = pitch * 0.72
    shades = ((accent, 1.0), (accent, 0.62), (tint, 0.5))
    parts = []
    for index in range(spines):
        row, column = divmod(index, count)
        height = 38 + (index * 37) % 13
        color, opacity = shades[(index * 7) % 3]
        x = 72 + column * pitch + (pitch - width) / 2
        y = top + row * shelf + 52 - height
        parts.append(
            f'<rect x="{x:.1f}" y="{y}" width="{width:.1f}" height="{height}" rx="2" fill="{color}" fill-opacity="{opacity}"/>'
        )
    for row in range(rows):
        y = top + row * shelf + 56
        parts.append(
            f'<rect x="64" y="{y}" width="952" height="3" fill="{tint}" fill-opacity="0.22"/>'
        )
    return svg("".join(parts), fade=True)


def spine_note(novels: float) -> str:
    unit = spine_unit(novels)
    if unit in FRACTIONS:
        return f"One spine is {FRACTIONS[unit]} of 90,000 words."
    if unit == 1:
        return "One spine is one novel of 90,000 words."
    return f"One spine is {unit:,.0f} novels of 90,000 words."


def calendar(
    year: int, days: dict[str, int], first: str | None, last: str | None, theme: Theme
) -> str:
    _, accent, tint = theme
    ordered = sorted(days.values())
    steps = (
        [ordered[int(len(ordered) * share)] for share in (0.25, 0.5, 0.75)]
        if ordered
        else []
    )
    begin = date.fromisoformat(first) if first else date(year, 12, 31)
    end = date.fromisoformat(last) if last else date(year, 1, 1)
    cell, step, row_height = 27, 31, 268
    block = 6 * step + cell
    parts = []
    for month in range(12):
        left = 72 + (month % 4) * (block + (936 - 4 * block) / 3)
        top = 20 + (month // 4) * row_height
        parts.append(
            text(
                left,
                top + 28,
                MONTHS[month][:3].upper(),
                32,
                tint,
                'fill-opacity="0.8" letter-spacing="3"',
            )
        )
        day = date(year, month + 1, 1)
        slot = day.weekday()
        while day.month == month + 1:
            x = left + (slot % 7) * step
            y = top + 46 + (slot // 7) * step
            count = days.get(day.isoformat(), 0)
            if day < begin or day > end:
                style = (
                    f'fill="none" stroke="{tint}" stroke-opacity="0.3" stroke-width="2"'
                )
            elif count == 0:
                style = f'fill="{tint}" fill-opacity="0.22"'
            else:
                level = sum(count > limit for limit in steps)
                style = (
                    f'fill="{accent}" fill-opacity="{(0.34, 0.56, 0.78, 1.0)[level]}"'
                )
            parts.append(
                f'<rect x="{x:.1f}" y="{y}" width="{cell}" height="{cell}" rx="7" {style}/>'
            )
            day += timedelta(days=1)
            slot += 1
    legend = 3 * row_height + 10
    parts.append(text(72, legend + 27, "less", 32, tint, 'fill-opacity="0.8"'))
    for index, opacity in enumerate((0.22, 0.34, 0.56, 0.78, 1.0)):
        color = tint if index == 0 else accent
        parts.append(
            f'<rect x="{150 + index * 42}" y="{legend}" width="32" height="32" rx="8" fill="{color}" fill-opacity="{opacity}"/>'
        )
    parts.append(text(372, legend + 27, "more", 32, tint, 'fill-opacity="0.8"'))
    parts.append(
        f'<rect x="512" y="{legend + 1}" width="30" height="30" rx="8" fill="none" stroke="{tint}" stroke-opacity="0.3" stroke-width="2"/>'
    )
    parts.append(text(560, legend + 27, "no logs", 32, tint, 'fill-opacity="0.8"'))
    return svg("".join(parts), legend + 140)


def dial(hours: list[int], theme: Theme) -> str:
    _, accent, tint = theme
    cx, cy, inner, span = 540, 520, 170, 300
    most = max(hours, default=0) or 1
    peak = hours.index(max(hours)) if any(hours) else -1
    parts = [
        f'<circle cx="{cx}" cy="{cy}" r="{inner - 20}" fill="{tint}" fill-opacity="0.06"/>'
    ]
    ends: list[float] = [cy - inner, cy + inner]
    for hour, value in enumerate(hours):
        color = (
            f'stroke="{accent}"'
            if hour == peak
            else f'stroke="{tint}" stroke-opacity="0.32"'
        )
        angle = 2 * pi * (hour + 0.5) / 24
        reach = inner + 18 + span * value / most
        ends += [cy - reach * cos(angle) - 15, cy - reach * cos(angle) + 15]
        parts.append(
            f'<line {ray(cx, cy, angle, inner, reach)} {color} stroke-width="30" stroke-linecap="round"/>'
        )
    for hour in (0, 6, 12, 18):
        angle = 2 * pi * hour / 24
        x, y = cx + (inner - 58) * sin(angle), cy - (inner - 58) * cos(angle) + 12
        parts.append(
            text(
                x,
                y,
                f"{hour:02d}",
                34,
                tint,
                'text-anchor="middle" fill-opacity="0.75"',
            )
        )
    top, bottom = floor(min(ends)), ceil(max(ends))
    return svg("".join(parts), bottom - top, top=top)


def ranks(items: list[dict[str, Any]]) -> str:
    rows = "".join(
        f'<div class="rank{" lead" if index == 0 else ""}"><div class="rank-head">'
        f'<span class="name">{esc(item["name"])}</span>'
        f'<span class="share">{percent(float(item["share"]))}</span></div>'
        f'<div class="track"><i style="width:{max(float(item["share"]) * 100, 2):.1f}%"></i></div></div>'
        for index, item in enumerate(items)
    )
    return f'<div class="ranks">{rows}</div>'


def slices(items: list[tuple[str, float]], box: Box) -> list[tuple[str, float, Box]]:
    if len(items) < 2:
        return [(name, share, box) for name, share in items]
    total = sum(share for _, share in items) or 1
    sums = [sum(share for _, share in items[:cut]) for cut in range(1, len(items))]
    cut = min(range(1, len(items)), key=lambda at: abs(sums[at - 1] - total / 2))
    part = sums[cut - 1] / total
    x, y, width, height = box
    if width >= height:
        first: Box = (x, y, width * part, height)
        second: Box = (x + width * part, y, width * (1 - part), height)
    else:
        first = (x, y, width, height * part)
        second = (x, y + height * part, width, height * (1 - part))
    return slices(items[:cut], first) + slices(items[cut:], second)


def treemap(items: list[dict[str, Any]], theme: Theme) -> str:
    _, accent, tint = theme
    shares = [(str(item["name"]), float(item["share"])) for item in items]
    rest = max(1 - sum(share for _, share in shares), 0)
    if rest > 0.001:
        shares.append(("Other", rest))
    parts = []
    for index, (name, share, (x, y, width, height)) in enumerate(
        slices(shares, (72, 90, 936, 780))
    ):
        other = rest > 0.001 and index == len(shares) - 1
        fill = (
            f'fill="{tint}" fill-opacity="0.16"'
            if other
            else f'fill="{accent}" fill-opacity="{max(1 - index * 0.2, 0.3):.2f}"'
        )
        parts.append(
            f'<rect x="{x + 6:.1f}" y="{y + 6:.1f}" width="{max(width - 12, 1):.1f}" '
            f'height="{max(height - 12, 1):.1f}" rx="22" {fill}/>'
        )
        ink = "#121212" if index == 0 else "#fff"
        figure = percent(share)
        room = width - 12 - 2 * 28
        if room >= 6 * 24 and height >= 136:
            parts.append(
                text(
                    x + 34,
                    y + 64,
                    clip(name, int(room / 24)),
                    40,
                    ink,
                    'font-weight="700"',
                )
            )
            parts.append(text(x + 34, y + 110, figure, 34, ink, 'fill-opacity="0.75"'))
        elif room >= len(figure) * 21 and height >= 76:
            parts.append(text(x + 34, y + 54, figure, 34, ink, 'fill-opacity="0.8"'))
    return svg("".join(parts))


def type_stack(items: list[dict[str, Any]]) -> str:
    if not items:
        return ""
    lead = float(items[0]["share"]) or 1
    lines = []
    size = 210.0
    for index, item in enumerate(items):
        name = str(item["name"])
        size = max(
            min(
                size,
                210 * sqrt(float(item["share"]) / lead),
                740 / (0.56 * max(len(name), 1)),
            ),
            52,
        )
        lines.append(
            f'<div class="word{" lead" if index == 0 else ""}" style="font-size:{size:.0f}px">'
            f"{esc(name)}<span>{percent(float(item['share']))}</span></div>"
        )
    return f'<div class="stack">{"".join(lines)}</div>'


def radar(traits: dict[str, float], limits: dict[str, float], theme: Theme) -> str:
    _, accent, tint = theme
    cx, cy, radius = 540, 470, 260
    keys = list(TRAITS)

    def point(index: int, scale: float) -> tuple[float, float]:
        angle = -pi / 2 + 2 * pi * index / len(keys)
        return cx + radius * scale * cos(angle), cy + radius * scale * sin(angle)

    def outline(scales: list[float]) -> str:
        return " ".join(
            f"{x:.1f},{y:.1f}"
            for x, y in (point(index, scale) for index, scale in enumerate(scales))
        )

    parts = [
        f'<polygon points="{outline([scale] * len(keys))}" fill="none" stroke="{tint}" stroke-opacity="0.16" stroke-width="2"/>'
        for scale in (0.25, 0.75, 1.0)
    ]
    parts.append(
        f'<polygon points="{outline([0.5] * len(keys))}" fill="none" stroke="{tint}" stroke-opacity="0.6" '
        'stroke-width="3" stroke-dasharray="10 10"/>'
    )
    for index in range(len(keys)):
        x, y = point(index, 1.0)
        parts.append(
            f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{tint}" stroke-opacity="0.16" stroke-width="2"/>'
        )
    scores = [max(min(traits.get(key, 0.0) / limits[key], 2) / 2, 0.03) for key in keys]
    parts.append(
        f'<polygon class="shape" points="{outline(scores)}" fill="{accent}" fill-opacity="0.32" stroke="{accent}" '
        'stroke-width="5" stroke-linejoin="round"/>'
    )
    for index, key in enumerate(keys):
        x, y = point(index, scores[index])
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10" fill="{accent}"/>')
        label, shape = TRAITS[key]
        lx, ly = point(index, 1.3)
        parts.append(
            text(
                lx, ly - 6, label, 32, tint, 'text-anchor="middle" fill-opacity="0.75"'
            )
        )
        parts.append(
            text(
                lx,
                ly + 38,
                shape.format(traits.get(key, 0.0)),
                40,
                "#fff",
                'text-anchor="middle" font-weight="700"',
            )
        )
    parts.append(
        text(
            cx,
            900,
            "Dashed line: the mark each type must pass.",
            32,
            tint,
            'text-anchor="middle" fill-opacity="0.75"',
        )
    )
    return svg("".join(parts), 940)


def tiles(cells: list[tuple[str, str, str, str]]) -> str:
    rows = "".join(
        f'<div class="tile"><span class="ico" style="background:{color}">{glyph(name)}</span>'
        f"<small>{esc(label)}</small><strong>{esc(value)}</strong></div>"
        for name, color, label, value in cells
    )
    return f'<div class="tiles">{rows}</div>'


def remark(words: str) -> str:
    return f'<p class="note">{esc(words)}</p>'


def chip(label: str, value: str) -> str:
    return f'<span class="chip"><small>{esc(label)}</small><b>{esc(value)}</b></span>'


def diff_stat(added: int, removed: int) -> str:
    total = added + removed
    green = (
        min(max(round(5 * added / total), 1 if added else 0), 4 if removed else 5)
        if total
        else 0
    )
    squares = "".join(
        "<i></i>"
        if index < green
        else '<i class="del"></i>'
        if total
        else '<i class="none"></i>'
        for index in range(5)
    )
    return (
        f'<span class="diff" role="img" aria-label="{added:,} lines added, {removed:,} lines removed">'
        f'<b class="add">+{compact(added)}</b><b class="del">−{compact(removed)}</b>'
        f'<span class="squares">{squares}</span></span>'
    )


def card(
    count: str,
    year: int,
    slug: str,
    theme: Theme,
    label: str,
    story: str,
    visual: str,
    after: str,
) -> str:
    background, accent, tint = theme
    return (
        f'<section class="card card-{slug}" style="--bg:{background};--accent:{accent};--tint:{tint}">'
        f'<header class="top"><span class="mark">{PRODUCT} <i>{year}</i></span>'
        f'<span class="count">{count}</span></header>'
        f'<div class="copy"><div class="label">{esc(label)}</div><p class="story">{story}</p>{after}</div>'
        f'<div class="visual">{visual}</div></section>'
    )


def opening(year: int) -> str:
    theme = THEMES[WORLDS[0]]
    return card(
        "",
        year,
        "cover",
        theme,
        f"Your {year} with AI",
        "",
        year_ring(year, {}, None, None, theme),
        remark("Everything stays on this machine."),
    )


def stopped(year: int) -> str:
    return card(
        "",
        year,
        "stopped",
        STOPPED,
        "The recap stopped",
        f'{icon("alert")}<span class="message"></span>',
        year_ring(year, {}, None, None, STOPPED),
        remark(""),
    )


def build(recap: Recap) -> list[Card]:
    year: int = recap["year"]
    tokens: dict[str, int] = recap["tokens"]
    hours: list[int] = recap["hours"]
    weekdays: list[int] = recap["weekdays"]
    months: list[float] = recap["months"]
    models: list[dict[str, Any]] = recap["models"]
    tools: list[dict[str, Any]] = recap["tools"]
    languages: list[dict[str, Any]] = recap["languages"]
    projects: list[dict[str, Any]] = recap["projects"]
    days: dict[str, int] = recap["days"]
    kind: dict[str, Any] = recap["archetype"]
    busiest: dict[str, Any] = recap["busiest_day"] or {}
    first: str | None = recap["first_day"]
    last: str | None = recap["last_day"]
    replies: int = recap["replies"]
    minutes: int = recap["ai_minutes"]
    streak: int = recap["longest_streak"]
    span = (
        short_date(first)
        if first == last
        else f"{short_date(first)} – {short_date(last)}"
    )
    spend = money(recap["cost"]) if replies > recap["unpriced_replies"] else DASH
    unpriced = (
        f" Replies on a model without a price: {recap['unpriced_replies']:,}. The spend leaves them out."
        if recap["unpriced_replies"]
        else ""
    )
    peak_month = months.index(max(months)) if any(months) else -1
    month_line = (
        f" <b>{MONTHS[peak_month]}</b> cost the most, at <b>{money(months[peak_month])}</b>."
        if peak_month >= 0
        else ""
    )
    night = kind["traits"]["night"]
    hour_icon = "moon" if night >= 0.35 else "sun"
    novels = tokens["output"] / NOVEL_TOKENS
    novel_count = (
        f"about <b>{many(round(novels), 'novel')}</b>"
        if novels >= 0.5
        else "<b>less than one novel</b>"
    )
    weekday_peak = WEEKDAYS[weekdays.index(max(weekdays))] if any(weekdays) else DASH
    peak_hour = f"{hours.index(max(hours)):02d}:00" if any(hours) else DASH

    def top(items: list[dict[str, Any]]) -> tuple[str, str]:
        return (
            (str(items[0]["name"]), percent(float(items[0]["share"])))
            if items
            else (DASH, DASH)
        )

    model, model_share = top(models)
    tool, tool_share = top(tools)
    language, language_share = top(languages)
    project, project_share = top(projects)
    kind_theme = TYPE_THEMES.get(kind["key"], TYPE_THEMES["steady"])
    commits: dict[str, Any] | None = recap.get("git")
    weeks: list[int] = commits["weeks"] if commits else [0] * 53
    shipped_visual = columns(
        [float(value) for value in weeks],
        (),
        f"{max(weeks)}",
        THEMES["shipped"],
        commits["ai_weeks"] if commits else [False] * 53,
        [
            ((date(year, month + 1, 1) - date(year, 1, 1)).days / 7, letter)
            for month, letter in enumerate(MONTH_LETTERS)
        ],
        400,
    )
    stats = (
        (
            MONTHS[commits["best_month"] - 1],
            WEEKDAYS[commits["best_weekday"]],
            f"{commits['ai_coauthored']:,}",
        )
        if commits
        else (DASH, DASH, DASH)
    )
    shipped_after = (
        '<div class="chips">'
        f"{diff_stat(commits['added'] if commits else 0, commits['removed'] if commits else 0)}"
        '<div class="stats">'
        f"{chip('Best month', stats[0])}{chip('Best day', stats[1])}"
        f"{chip('AI co-authors', stats[2])}</div></div>"
    )
    if commits:
        shipped_story = (
            f"You shipped {lead('commit', many(commits['commits'], 'commit'))} in <b>{many(commits['repos'], 'repo')}</b>. "
            f"<b>{commits['ai_day_share']:.0%}</b> of them landed on days you worked with AI."
        )
        shipped_after += remark(
            "Bright weeks had AI work. The share counts the days your logs cover."
        )
    else:
        shipped_story = "No commits of yours turned up in the repos where AI worked."
        shipped_after += remark("The recap reads only your local git history.")
    sections: list[tuple[str, Theme, str, str, str, str]] = [
        (
            "cover",
            THEMES["cover"],
            f"Your {year} with AI",
            (
                f"You worked with AI on {lead('calendar', many(len(days), 'day'))}, across "
                f"<b>{many(recap['sessions'], 'session')}</b> and <b>{many(replies, 'reply', 'replies')}</b>."
            ),
            year_ring(year, days, first, last, THEMES["cover"]),
            remark(
                f"From your {recap['source']} logs, {span}. Claude Code removes old logs."
            ),
        ),
        (
            "time",
            THEMES["time"],
            "Time with AI",
            (
                f"Your agents worked for {lead('clock', many(minutes, 'minute'))}. That is "
                f"{hours_line(minutes)}, and <b>{weekday_peak}</b> was your busiest day."
            ),
            columns(
                [float(value) for value in weekdays],
                WEEKDAY_LETTERS,
                f"{max(weekdays, default=0):,}",
                THEMES["time"],
            ),
            remark("Each bar shows the replies on one weekday."),
        ),
        (
            "tokens",
            THEMES["tokens"],
            "Tokens",
            (
                f"{lead('hex', f'{compact(tokens['total'])} tokens')} went through the models. "
                f"They wrote <b>{compact(tokens['output'])}</b> for you, {novel_count}."
            ),
            book_wall(novels, THEMES["tokens"]),
            remark(spine_note(novels)),
        ),
        (
            "spend",
            THEMES["spend"],
            "Estimated spend",
            f"At API list prices, your year comes to {lead('coin', spend)}.{month_line}",
            columns(
                months,
                MONTH_LETTERS,
                money(max(months, default=0)),
                THEMES["spend"],
            ),
            remark(
                f"An estimate at the API prices of {recap['prices_as_of']}. A subscription bills differently.{unpriced}"
            ),
        ),
        (
            "days",
            THEMES["days"],
            "Active days",
            (
                f"You showed up on <b>{many(len(days), 'day')}</b>. Your longest streak ran {lead('flame', many(streak, 'day'))}, "
                f"and <b>{short_date(busiest.get('date'))}</b> was your busiest day."
            ),
            calendar(year, days, first, last, THEMES["days"]),
            "",
        ),
        (
            "hours",
            THEMES["hours"],
            "Peak hour",
            (
                f"{lead(hour_icon, peak_hour)} was your busiest hour. "
                f"<b>{night:.0%}</b> of your replies came between 22:00 and 05:00."
            ),
            dial(hours, THEMES["hours"]),
            "",
        ),
        (
            "models",
            THEMES["models"],
            "Top model",
            (
                f"{lead('chip', esc(model))} answered <b>{model_share}</b> of your replies, "
                f"out of <b>{many(recap['model_count'], 'model')}</b>."
            ),
            ranks(models),
            "",
        ),
        (
            "projects",
            THEMES["projects"],
            "Projects",
            (
                f"AI worked in {lead('folder', many(recap['project_count'], 'project'))}. "
                f"<b>{esc(project)}</b> took <b>{project_share}</b> of the replies."
            ),
            treemap(projects, THEMES["projects"]),
            ""
            if recap["projects_shown"]
            else remark("Names hidden. Run with --show-projects to show them."),
        ),
        (
            "shipped",
            THEMES["shipped"],
            "Shipped",
            shipped_story,
            shipped_visual,
            shipped_after,
        ),
        (
            "tools",
            THEMES["tools"],
            "Top tool",
            (
                f"{lead('terminal', esc(tool))} led your <b>{many(recap['tool_calls'], 'tool call')}</b>, "
                f"with <b>{tool_share}</b> of them."
            ),
            ranks(tools),
            "",
        ),
        (
            "languages",
            THEMES["languages"],
            "Top language",
            f"You edited {lead('doc', esc(language))} the most: <b>{language_share}</b> of all file edits.",
            type_stack(languages),
            "",
        ),
        (
            "type",
            kind_theme,
            "Your AI type",
            f"{lead('spark', f'{esc(kind['name'])}.')} {esc(kind['line'])}",
            radar(kind["traits"], kind["limits"], kind_theme),
            "",
        ),
        (
            "summary",
            THEMES["summary"],
            f"Your {year}",
            f"<b>{esc(kind['name'])}</b>",
            tiles(
                [
                    ("clock", THEMES["time"][1], "Minutes with AI", f"{minutes:,}"),
                    ("hex", THEMES["tokens"][1], "Tokens", compact(tokens["total"])),
                    ("coin", THEMES["spend"][1], "Est. spend", spend),
                    ("calendar", THEMES["days"][1], "Active days", f"{len(days)}"),
                    (
                        "commit",
                        THEMES["shipped"][1],
                        "Commits",
                        f"{commits['commits']:,}" if commits else DASH,
                    ),
                    ("flame", THEMES["days"][1], "Longest streak", many(streak, "day")),
                    ("chip", THEMES["models"][1], "Top model", model),
                    ("doc", THEMES["languages"][1], "Top language", language),
                    ("terminal", THEMES["tools"][1], "Top tool", tool),
                    (hour_icon, THEMES["hours"][1], "Peak hour", peak_hour),
                ]
            ),
            remark(f"From your {recap['source']} logs, {span}. Make yours at {HOME}"),
        ),
    ]
    return [
        {
            "slug": f"{number:02d}-{slug}",
            "label": label,
            "background": theme[0],
            "accent": theme[1],
            "html": card(
                f"{number:02d} / {len(sections):02d}",
                year,
                slug,
                theme,
                label,
                story,
                visual,
                after,
            ),
        }
        for number, (slug, theme, label, story, visual, after) in enumerate(
            sections, start=1
        )
    ]


def page(title: str, body: str) -> str:
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{esc(title)}</title><style>{STYLE.read_text()}</style></head><body>{body}</body></html>"
    )

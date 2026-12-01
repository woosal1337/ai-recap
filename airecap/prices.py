import re

AS_OF = "2026-11-03"
SOURCE = "https://platform.claude.com/docs/en/about-claude/pricing"

PER_MILLION = {
    "claude-fable-5-2": (8.0, 40.0, 0.20),
    "claude-mythos-5-2": (8.0, 40.0, 0.20),
    "claude-fable-5-1": (10.0, 50.0, 0.25),
    "claude-mythos-5-1": (10.0, 50.0, 0.25),
    "claude-fable-5": (10.0, 50.0, 1.00),
    "claude-mythos-5": (10.0, 50.0, 1.00),
    "claude-opus-5-5": (4.0, 20.0, 0.20),
    "claude-opus-5": (5.0, 25.0, 0.50),
    "claude-opus-4-8": (5.0, 25.0, 0.50),
    "claude-opus-4-7": (5.0, 25.0, 0.50),
    "claude-opus-4-6": (5.0, 25.0, 0.50),
    "claude-opus-4-5": (5.0, 25.0, 0.50),
    "claude-opus-4-1": (15.0, 75.0, 1.50),
    "claude-opus-4": (15.0, 75.0, 1.50),
    "claude-sonnet-5-5": (2.0, 10.0, 0.10),
    "claude-sonnet-5": (2.0, 10.0, 0.20),
    "claude-sonnet-4-6": (3.0, 15.0, 0.30),
    "claude-sonnet-4-5": (3.0, 15.0, 0.30),
    "claude-sonnet-4": (3.0, 15.0, 0.30),
    "claude-haiku-5-5": (0.10, 0.50, 0.01),
    "claude-haiku-4-5": (1.0, 5.0, 0.10),
    "claude-3-7-sonnet": (3.0, 15.0, 0.30),
    "claude-3-5-sonnet": (3.0, 15.0, 0.30),
    "claude-3-5-haiku": (0.80, 4.0, 0.08),
}
FAST = {
    "claude-fable-5-2": 2.0,
    "claude-mythos-5-2": 2.0,
    "claude-opus-5-5": 2.0,
    "claude-opus-5": 2.0,
    "claude-opus-4-8": 2.0,
}
LONG_PROMPT = {"claude-haiku-5-5": (100_000, 5.0)}
SUFFIXES = re.compile(r"(-\d{8})?(\[[^\]]*\])?$")


def base_model(model: str) -> str:
    return SUFFIXES.sub("", model)


def model_key(model: str) -> str | None:
    key = base_model(model)
    return key if key in PER_MILLION else None


def cost(
    model: str,
    speed: str,
    fresh: int,
    write_5m: int,
    write_1h: int,
    read: int,
    output: int,
) -> float | None:
    key = model_key(model)
    if key is None:
        return None
    input_price, output_price, read_price = PER_MILLION[key]
    scale = FAST.get(key, 1.0) if speed == "fast" else 1.0
    limit, factor = LONG_PROMPT.get(key, (0, 1.0))
    if limit and fresh + write_5m + write_1h + read > limit:
        scale *= factor
    total = (
        fresh * input_price
        + write_5m * input_price * 1.25
        + write_1h * input_price * 2.0
        + read * read_price
        + output * output_price
    )
    return scale * total / 1_000_000

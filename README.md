# ai-recap

A year-in-review of your AI coding tool use, made on your own machine from your own logs.
It reads your Claude Code logs and your local git history, plays your year as a story page, and writes thirteen 9:16 PNG cards that you can share.

![Five of the thirteen cards, made from the built-in demo data](docs/images/cards.png)

## Features

- One command. It makes no network call and uploads nothing.
- A live page: it opens at the start, shows the real progress while the command reads your logs, then plays the cards one at a time.
- Thirteen cards in a fixed order: time, tokens, estimated spend, active days, peak hour, top model, projects, shipped commits, top tool, top language, your AI type, and a summary.
- The same layout for everyone, so two recaps are easy to compare.
- Private by default: no prompt text, file content, or file path in any output, and project names stay hidden unless you turn them on.
- A demo recap from built-in data, so you can see the cards before you run it on your logs.

![The story page in a browser, paused on the Shipped card](docs/images/page.png)

## Quick start

```bash
git clone https://github.com/woosal1337/ai-recap.git
cd ai-recap
python3 -m airecap
```

The command opens `ai-recap-2026/index.html` in your browser. The PNG cards go to `ai-recap-2026/cards/`.

To see the cards without your logs, run `python3 -m airecap --demo`.
To install the `airecap` command, run `uv tool install .` or `pipx install .` in the clone.

## What it reads

| Source | What the recap keeps |
| --- | --- |
| `~/.claude/projects/**/*.jsonl` | For each reply: the time, the model, the token counts, the tool names, and the file extension of each edit |
| The local git history of each repo where Claude Code worked | For each of your commits: the time and the counts of added and removed lines |

It never keeps prompt text, reply text, file contents, file paths, commit messages, email addresses, or repo names.
Project folder names show on the cards only with `--show-projects`.

## Options

| Option | Effect |
| --- | --- |
| `--year YEAR` | The calendar year, in local time. The current year by default. |
| `--out FOLDER` | The output folder. `ai-recap-YEAR` by default. |
| `--no-open` | Do not open the page. For scripts and agents. |
| `--show-projects` | Show project folder names on the cards. |
| `--no-png` | Write the page and `recap.json` only. |
| `--chrome PATH` | The Chrome or Chromium binary for the PNG cards. |
| `--source FOLDER` | Another Claude Code projects folder. |
| `--no-git` | Skip the local git history. |
| `--demo [full, sparse, tiny]` | Make a recap from built-in data, and read no log. |

On the page, the arrow keys move between cards, Space pauses, G shows all cards, and Escape goes back to the story.

## For AI agents

Run the command with `--no-open`, and read the result from `recap.json`. Do not read the log files.

```bash
python3 -m airecap --year 2026 --no-open --out "$HOME/ai-recap-2026"
```

The command prints the path of `index.html` and of each PNG card, and exits with code 0. It exits with code 1 when it finds no log folder, when it finds no replies in the year, or when the PNG step fails.

| Field in `recap.json` | Holds |
| --- | --- |
| `ai_minutes` | Minutes with an agent at work |
| `tokens` | Tokens by kind, and `total` |
| `cost`, `prices_as_of`, `unpriced_replies` | The estimated spend in US dollars, the date of the price table, and the replies without a price |
| `active_days`, `longest_streak`, `busiest_day` | Days with a reply |
| `models`, `tools`, `languages`, `projects` | The top five of each, with `count` and `share` |
| `archetype` | The AI type: `name`, `line`, and the `traits` behind it |
| `git` | Your commits, repos, added and removed lines, and the share of commits on AI days. `null` when it found no commits. |

The Claude Code skill in `skill/` runs the same command. To use it, link the folder into your skills folder: `ln -s "$PWD/skill" ~/.claude/skills/ai-recap`.

## Questions

**The command found no Chrome.** You still get the page and `recap.json`. Give a Chrome, Chromium, Edge, or Brave binary with `--chrome PATH` to get the PNG cards.

**The recap misses my older months.** Claude Code removes old transcripts. The `cleanupPeriodDays` setting in `~/.claude/settings.json` sets how many days it keeps them. The cover card shows the dates that your logs still hold.

**What does the estimated spend mean?** It multiplies your token counts by the public API list prices of 2026-11-03. A Pro, Max, Team, or Enterprise plan bills differently.

## Documentation

- [Cards](docs/cards.md): the sequence, the metrics, the AI type, the look, and the page
- [Data sources](docs/data-sources.md): the log fields, the dedupe, the cost, and the other tools
- [Stack](docs/stack.md)
- [Decisions](docs/decisions/)
- [Quality gates](docs/quality.md)
- [Code standards](docs/standards.md)

## Requirements

- Python 3.12 or later. No packages.
- For the PNG cards: Chrome, Chromium, Edge, or Brave. Without one, you get the page and `recap.json`.
- For the page: a current Chrome, Safari, Firefox, or Edge.

## Status

The Claude Code reader and the local git reader work. Readers for Codex CLI, Gemini CLI, OpenCode, and Pi are not built yet.

## License

The owner has not chosen a license yet.

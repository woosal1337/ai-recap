# ai-recap

A year-in-review of your AI coding tool use, made on your own machine from your own logs.
It writes one HTML page and thirteen 9:16 PNG cards that you can share. `ai-recap` is a working name.

## Features

- Reads the Claude Code logs in `~/.claude/projects`. Makes no network call.
- Thirteen cards in a fixed order: time, tokens, estimated spend, active days, peak hour, top model, projects, shipped commits, top tool, top language, your AI type, and a summary.
- Reads your local git history in the repos where AI worked: commits, lines, and how many landed on AI days.
- The same layout for everyone, so two recaps are easy to compare.
- Project names are hidden unless you turn them on. No prompt text, file content, or path goes on a card.
- A Claude Code skill: say "make my AI recap".

## Quick start

```bash
git clone git@github.com:woosal1337/ai-recap.git
cd ai-recap
python3 -m airecap --year 2026
```

Open `ai-recap-2026/index.html`. The share cards are in `ai-recap-2026/cards/`.

| Option | Effect |
| --- | --- |
| `--year YEAR` | The calendar year, in local time. The current year by default. |
| `--out FOLDER` | The output folder. `ai-recap-YEAR` by default. |
| `--show-projects` | Show project folder names on the cards. |
| `--no-png` | Write the HTML page and `recap.json` only. |
| `--chrome PATH` | The Chrome or Chromium binary for the PNG cards. |
| `--source FOLDER` | Another Claude Code projects folder. |
| `--no-git` | Skip the local git history. |

To use the skill, link the `skill` folder into your skills folder:

```bash
ln -s "$PWD/skill" ~/.claude/skills/ai-recap
```

## Documentation

- [Cards](docs/cards.md): the sequence, the metrics, the AI type, and the look
- [Data sources](docs/data-sources.md): the Claude Code log fields, the dedupe, the cost, and the other tools
- [Stack](docs/stack.md)
- [Decision 0001](docs/decisions/0001-local-python-and-headless-chrome.md)
- [Quality gates](docs/quality.md)
- [Code standards](docs/standards.md)

## Requirements

- Python 3.12 or later. No packages.
- For the PNG cards: Chrome, Chromium, Edge, or Brave. Without one, you get the HTML page only.

## Status

The Claude Code reader works. The spend is an estimate at the API list prices of 2026-11-03. A subscription bills differently.
Claude Code removes old transcripts, so a recap covers only the days that your logs still hold.
Readers for Codex CLI, Gemini CLI, OpenCode, and Pi are not built yet.

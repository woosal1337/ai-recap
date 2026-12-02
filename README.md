<p align="center">
  <img src="docs/images/logo.svg" width="112" alt="The ai-recap logo: a ring of rays that grow through the year">
</p>
<h1 align="center">AI Recap</h1>
<p align="center">Your year with AI, as story cards.</p>

One command reads the Claude Code logs on your own machine, plays your year as a story page, and writes thirteen 9:16 cards and one video that you can share. Nothing leaves your machine.

![Five of the thirteen cards, made from the built-in demo data](docs/images/cards.png)

## Make yours

Give this line to your coding agent:

```text
Make my AI recap with https://github.com/woosal1337/ai-recap. Follow the section "For AI agents" in its README.
```

Or run it yourself, with [uv](https://docs.astral.sh/uv/):

```bash
uvx --from git+https://github.com/woosal1337/ai-recap airecap
```

Without uv, use Python 3.12 or later:

```bash
git clone https://github.com/woosal1337/ai-recap.git
cd ai-recap
python3 -m airecap
```

The command opens a page in your browser. The page shows the progress while the command reads your logs, then it plays your cards. The PNG cards go to `ai-recap-2026/cards/`, and the video is `ai-recap-2026/recap.mp4`.

To see the cards before you run it on your logs, add `--demo`.

![The story page in a browser, paused on the Shipped card](docs/images/page.png)

## What you get

- Thirteen cards in a fixed order: your year, time with AI, tokens, estimated spend, active days, peak hour, top model, projects, shipped commits, top tool, top language, your AI type, and a summary.
- The same layout for everyone, so two recaps are easy to compare.
- One video of the whole story, `recap.mp4`: 1080 by 1920, about 53 seconds.
- A story page with a loading card, transitions, and a view of all cards with one "Save video" button.
- `recap.json` with every number on the cards.

## Share your cards

- `recap.mp4` is the story as one video, for Reels, TikTok, Shorts, and X. The "Save video" button on the page downloads it.
- `13-summary.png` is the one card for a post. It holds your ten main numbers.
- Each card is 1080 by 1920 pixels. This is the story size of Instagram, TikTok, and WhatsApp.
- On X, attach up to four cards to one post. A tall image opens in full when a reader taps it.
- Project names are hidden on the cards. Look at each card before you share it.

## What it reads

| Source | What the recap keeps |
| --- | --- |
| `~/.claude/projects/**/*.jsonl` | For each reply: the time, the model, the token counts, the tool names, and the file extension of each edit |
| The local git history of each repo where Claude Code worked | For each of your commits: the time and the counts of added and removed lines |

It never keeps prompt text, reply text, file contents, file paths, commit messages, email addresses, or repo names.
It makes no network call. [The security policy](SECURITY.md) gives the full model.

## Which AI tools

Any agent that can run a shell command can make the recap for you. The recap counts only the work that Claude Code logged.

| Tool | Can run the command | Is in the recap |
| --- | --- | --- |
| Claude Code | Yes | Yes |
| Codex CLI, Gemini CLI, OpenCode, Pi | Yes | Not yet. These tools keep token counts on disk, and a reader for each is planned. |
| Cursor | Yes | No. Cursor keeps no token counts on disk. |
| Grok and other agents | Yes | No. Their log formats are not checked yet. |

A machine without Claude Code logs gives the message "No log folder". `--demo` works on every machine.

## Keep a full year of logs

Claude Code deletes a transcript after 30 days by default. A recap can only count the days that your logs still hold, and the first card shows these dates.
To keep a full year for your next recap, add this to `~/.claude/settings.json` today:

```json
{
  "cleanupPeriodDays": 400
}
```

## Options

| Option | Effect |
| --- | --- |
| `--year YEAR` | The calendar year, in local time. The current year by default. |
| `--out FOLDER` | The output folder. `ai-recap-YEAR` by default. |
| `--demo [full, sparse, tiny]` | Make a recap from built-in data, and read no log. |
| `--show-projects` | Show project folder names on the cards. |
| `--no-open` | Do not open the page. For a machine without a desktop. |
| `--no-png` | Write the page and `recap.json` only: no PNG cards and no video. |
| `--no-video` | Skip the video. |
| `--no-git` | Skip the local git history. |
| `--chrome PATH` | The Chrome or Chromium binary for the PNG cards and the video. |
| `--source FOLDER` | Another Claude Code projects folder. |

On the page, the arrow keys move between cards, Space pauses, G shows all cards, and Escape goes back to the story.

## For AI agents

Obey these steps when a person asks you for their AI recap.

1. Use the current year, unless the person names a year. Replace `YEAR` in each command.
2. If `uv --version` works, run this command:

   ```bash
   uvx --from git+https://github.com/woosal1337/ai-recap airecap --year YEAR --out "$HOME/ai-recap-YEAR"
   ```

3. If uv is missing and `python3 --version` shows 3.12 or later, run these commands:

   ```bash
   git clone https://github.com/woosal1337/ai-recap.git
   cd ai-recap
   python3 -m airecap --year YEAR --out "$HOME/ai-recap-YEAR"
   ```

4. If both are missing, ask the person before you install uv.
5. Give the command a timeout of 10 minutes. A large log folder takes 1 to 3 minutes, and the video takes about 30 seconds more.
6. Let the command open the page in the browser, so the person sees the progress and the story. Add `--no-open` only on a machine without a desktop.
7. Read `recap.json` in the output folder. Do not read the log files.
8. Tell the person these facts:
   - The path of `index.html`, of the `cards` folder, and of `recap.mp4`.
   - The minutes, the tokens, the estimated spend, the active days, the commits, and the AI type.
   - The dates that the logs cover, from `first_day` and `last_day`.
9. Give the person a short caption for the summary card. Use this form:

   ```text
   My YEAR with AI: 27,716 minutes with agents, 3.71B tokens, 1,090 commits. My type: The Conductor. Make yours at github.com/woosal1337/ai-recap
   ```

Rules:

- Do not upload, post, or send the cards or `recap.json`. The person shares them.
- Do not quote prompt text, file contents, or project names from the logs.
- Add `--show-projects` only when the person asks for project names on the cards.
- Call the spend an estimate at public API list prices. A subscription bills differently.

| Field in `recap.json` | Holds |
| --- | --- |
| `year`, `first_day`, `last_day` | The year, and the first and last day with a reply |
| `ai_minutes` | Minutes with an agent at work |
| `tokens` | Tokens by kind, and `total` |
| `cost`, `prices_as_of`, `unpriced_replies` | The estimated spend in US dollars, the date of the price table, and the replies without a price |
| `active_days`, `longest_streak`, `busiest_day` | Days with a reply |
| `sessions`, `replies`, `subagents` | Counts |
| `models`, `tools`, `languages`, `projects` | The top five of each, with `count` and `share` |
| `archetype` | The AI type: `name`, `line`, and the `traits` behind it |
| `git` | The commits, the repos, the added and removed lines, and the share of commits on AI days. `null` when it found no commits. |

| Result | Cause | What to do |
| --- | --- | --- |
| Exit code 0, PNG cards exist | A normal run | Report as step 8 says. |
| Exit code 0, a line about Chrome | No Chrome or Chromium on the machine | The page and `recap.json` exist. For PNG cards, run again with `--chrome PATH`. |
| Exit code 0, a line about ffmpeg | No ffmpeg on the machine | The page and the cards exist. For the video, ask the person before you install ffmpeg, then run again. |
| Exit code 1, "No log folder" | No Claude Code logs at `~/.claude/projects` | Ask the person for the folder, then use `--source FOLDER`. |
| Exit code 1, "No Claude Code replies" | No log for that year | Check the year. Tell the person that Claude Code deletes old transcripts. |
| "needs Python 3.12 or later" | An old Python | Use the uv command of step 2. |

For Claude Code, the folder `skill/` holds a skill that runs the same command. To install it from a clone: `ln -s "$PWD/skill" ~/.claude/skills/ai-recap`.

## Questions

**The command found no Chrome.** You still get the page and `recap.json`. Give a Chrome, Chromium, Edge, or Brave binary with `--chrome PATH` to get the PNG cards.

**The command made no video.** The video needs ffmpeg. Install it, for example with `brew install ffmpeg`, then run the command again.

**The recap misses my older months.** Claude Code deleted those transcripts. Read [Keep a full year of logs](#keep-a-full-year-of-logs).

**What does the estimated spend mean?** It multiplies your token counts by the public API list prices of 2026-11-03. A Pro, Max, Team, or Enterprise plan bills differently.

**Does it support other tools?** Read [Which AI tools](#which-ai-tools). [The data sources](docs/data-sources.md) give the log format of each tool.

## Documentation

- [Cards](docs/cards.md): the sequence, the metrics, the AI type, the look, and the page
- [Data sources](docs/data-sources.md): the log fields, the dedupe, the cost, and the other tools
- [Stack](docs/stack.md)
- [Decisions](docs/decisions/)
- [Quality gates](docs/quality.md) and [code standards](docs/standards.md)
- [Contributing](CONTRIBUTING.md), [security policy](SECURITY.md), and [changelog](CHANGELOG.md)

## Requirements

- macOS or Linux. Windows is not tested.
- uv, or Python 3.12 or later. The command needs no packages.
- For the PNG cards: Chrome, Chromium, Edge, or Brave. Without one, you get the page and `recap.json`.
- For the video: ffmpeg with libx264, and one of these browsers.
- For the page: a current Chrome, Safari, Firefox, or Edge.

## Status

Version 0.1.0. The Claude Code reader and the local git reader work. Readers for Codex CLI, Gemini CLI, OpenCode, and Pi are not built yet.

## License

[MIT](LICENSE)

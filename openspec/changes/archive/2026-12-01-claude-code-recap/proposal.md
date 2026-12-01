## Why

People want a yearly view of their AI tool use, like the yearly music recaps: time, tokens, spend, active days, and a top model. The data sits in local logs. It must stay on the machine, and two recaps must be easy to compare.

## What Changes

- Add a command that reads the Claude Code logs for one calendar year and writes one HTML page, `recap.json`, and twelve 1080 by 1920 PNG cards.
- Add a fixed card sequence: cover, time, tokens, estimated spend, active days, peak hour, top model, projects, top tool, top language, AI type, and summary.
- Add a cost estimate from a dated table of API list prices.
- Add a Claude Code skill that runs the same command.

## Capabilities

### New Capabilities

- `year-recap`: read the local Claude Code logs for one year and write the recap page, the data file, and the share cards.

### Modified Capabilities

None.

## Impact

- New package `airecap/`, new `skill/` folder, new `tests/`.
- The checks in `PROJECT.json` now cover `airecap` and `tests`.
- No dependency. The PNG cards use a local Chrome or Chromium when one exists.

## Out of scope

- Readers for Codex CLI, Gemini CLI, OpenCode, Pi, and the other tools.
- A plan-aware cost for subscriptions.
- An animated story, a video, or a hosted share page.
- The final product name.

# 0001: Local Python with no dependencies, and a headless Chrome for the PNG cards

Date: 2026-12-01

## Context

The recap reads private logs: prompts, file contents, and folder names sit in the same files as the token counts.
A person must be able to trust that nothing leaves the machine, and must be able to run it with one command.
The output must be one HTML page and PNG cards at 1080 by 1920.

## Decision

1. Write the reader, the numbers, and the HTML in Python with the standard library only.
2. Render each PNG card with a local Chrome or Chromium in headless mode, from the same HTML.
3. Ship the Claude Code skill as a folder with `SKILL.md` and a link to the package. The skill runs the same command.
4. Keep the cost an estimate from a dated price table in the code. Make no network call for prices.

## Alternatives

| Option | Why not |
| --- | --- |
| Pillow or Cairo to draw the PNG cards | A dependency, and a second layout next to the HTML |
| A Node script with Playwright | A large dependency tree for a one-shot command |
| A hosted web page that takes an upload | It sends private logs off the machine |
| ccusage for the token counts | A dependency with its own network price fetch |
| A live price table from LiteLLM or the pricing page | A network call |

## Consequences

- A person needs Python 3.12 or later. The PNG cards also need Chrome, Chromium, Edge, or Brave.
- Without a browser, the command still writes the HTML page.
- The price table needs a manual update when the prices change. `AS_OF` shows its date on the spend card.
- A reader for each other tool is one new module that gives the same `Reply` records.

## Open questions

- The final product name. `ai-recap` is a working name.
- Whether to show a plan-aware cost for a subscription, for example the months of Max that the person paid.

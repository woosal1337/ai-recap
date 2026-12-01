## Context

The cards are 1080 by 1920 sections that `airecap/cards.py` writes. `index.html` shows them in a grid at 30 percent size. The command prints one line and then reads the logs for 15 to 100 seconds. The checks cover the numbers, but not the layout.

## Part 1: card defects to fix

The owner named the first two. The review of the 13 PNG cards found the rest.

| No. | Card | Defect | Fix |
| --- | --- | --- | --- |
| 1 | All | The icon tile sits about 14 px under the middle of the capital letters. | Size the tile with the `cap` unit and set `vertical-align` to `calc((1cap - <tile height>) / 2)`. |
| 2 | All | An icon can end a line while its value starts the next line. | Put the icon and its value in one `nowrap` span. |
| 3 | Shipped | Added and removed lines are plain text in a long note. | A diff stat chip: `+N` in `#3fb950`, `−N` in `#f85149`, and five squares split by the ratio, on a `#0d1117` chip with a `#30363d` border. Keep the plus and minus signs, so color is not the only label. |
| 4 | Shipped | The month letters under the weekly bars have uneven gaps. | Place each letter at the exact day position of the month start. |
| 5 | Shipped | The note has four lines of small text. | Move best month, best day, and AI co-authors into three small stat chips. Keep one short note. |
| 6 | Cover | The ring is left of center, and the fade mask cuts its rays. | Center the ring in the visual area. Keep every ray inside the card. |
| 7 | Tokens | The wall of spines fills half of its area when one spine is two novels. | Choose the number of novels for each spine so that the wall fills 10 to 12 shelves. |
| 8 | Active days | The calendar cells are small and faint. | Larger cells, stronger empty-day fill, and a larger legend. |
| 9 | Peak hour | The dial sits low and its hour labels are small. | Center the dial. Use the minimum text size. |
| 10 | Projects | Small blocks have labels that nobody can read. | Label a block only when the label fits at the minimum text size. |
| 11 | Summary | A gap of about 600 px sits between the name and the grid. | Let the grid start under the note and use the full height. |
| 12 | All | Some text is 26 to 30 px, which is under 10 pt on a phone. | Minimum text size 32 px on a 1080 px card. |

Rules for every card, checked by a test:

1. No element reaches outside the card.
2. No text is under 32 px.
3. The middle of each inline icon tile is within 2 px of the middle of the capital letters of its line.
4. The text block and the opaque part of the visual do not overlap, and keep at least 24 px apart.
5. The rules hold for three data sets: a full year, a sparse year, and a year with three replies.

The test opens each card in headless Chrome with `--dump-dom`. A small script in the test page measures the rules and writes the result into the page. The test skips when no Chrome exists, and it prints that it skipped.

The first run of the test on the old cards found these failures, for each demo size (79 to 81 in all):

| Rule | Failures |
| --- | --- |
| Icon tile | On all 12 cards with a tile, the tile sat 15.0 px under the middle of the capitals. |
| Text size | The card number at 28 px, the note at 30 px, the ring letters at 28 px, the calendar labels and legend at 26 px, the dial labels at 30 px, the radar labels at 30 px and its note at 28 px, and the summary labels at 30 px. |
| Outside the card | The cover rays on the full year, and one dial ray on the year with three replies. |
| Overlap | None. The Shipped peak label overlapped the text only after the chips moved into the text block, and the fix lowered the weekly chart. |

The test stays in the same commit as the card fixes, because the commit hook runs every test.

The review of the fixed cards found more to improve:

- Peak hour: the dial is centered on its drawn area, in the free zone above a bottom margin of 96 px.
- Top model and Top tool: the ranked list is HTML with five equal rows that fill the free zone, with larger names and thicker bars.
- Top language: the word stack is centered in the free zone, and a word is never larger than the word above it.
- Shipped: the card keeps its chips and its chart without commits, with a dash for each missing value. The diff stat shows at least one square of each color when both counts are above zero.
- A recap of one day shows one date, not a range.

## Part 2: the page

One file, `index.html`, with its CSS and JavaScript inline. It has three views.

1. **Loading.** The product mark, the stage in words ("Reading your logs", "Counting your commits", "Drawing your cards"), a progress bar with the real fraction, and a live count of replies. It shows for at least 1.2 seconds, then fades into the story.
2. **Story.** One card at a time, scaled to the window, on a backdrop in the color of the card. A row of 13 segments at the top shows the position. The story moves to the next card after 6 seconds. A person can pause it, go back, and go forward.
3. **All cards.** A grid of the 13 cards. Each has a "Save PNG" link to its file in `cards/`. The view also has "Play again", the path of `recap.json`, and one line about privacy.

Controls:

| Input | Action |
| --- | --- |
| Right arrow, tap on the right half | Next card |
| Left arrow, tap on the left half | Previous card |
| Space, press and hold | Pause and continue |
| G | All cards |
| Escape | Back to the story |
| `#5` in the address | Start at card 5 |

Each control is also a button with a label, for the keyboard and for a screen reader.

### Motion

- A card enters in this order: the label, the sentence line by line, the numbers count from zero, then the visual draws (bars grow from the baseline, rays extend, cells appear in date order, the radar shape grows from the center).
- Between cards: the old card fades and moves 2 percent back, the new card fades in, and the backdrop color blends. About 500 ms.
- Only `opacity` and `transform` change. No library.
- The motion rules sit under a `play` class on the card. A card without that class shows its final state. The PNG step never sets the class, so a PNG never shows a half-drawn card.
- With `prefers-reduced-motion`, cards change with a short fade only, numbers show their final value, and the story does not move alone.

### How the page gets its data without a server

The page cannot use `fetch` on a `file://` address. It loads small script files in its folder with a `script` tag:

| File | Content | Written |
| --- | --- | --- |
| `progress.js` | A call `__airecapProgress({stage, fraction, replies, commits, cards, message, fix})` | At the start, then at most five times each second, with a temporary file and `os.replace` |
| `recap-data.js` | A call `__airecapData({recap, cards})`. Each card has a slug, a label, the two theme colors, and its HTML. | One time, when the numbers are ready |

Stages: `read`, `git`, `story` (the data file exists, the story can start), `png` (the PNG cards are in work), `done`, and `error`.

The page loads `progress.js` every 300 ms with a new query string, until the stage is `done` or `error`. On `story`, it loads `recap-data.js` and starts. The "Save PNG" links turn on at `done`, when `cards` holds the number of PNG files that the run wrote. On `error`, the page shows the message and the fix. A run without PNG files, with `--no-png` or without Chrome, ends at `done` with a message and a fix, and the all-cards view shows them in place of the links.

The command checks the log folder before it writes a file, so a missing folder still writes nothing. A year without replies ends at `error` after the page exists, so the open page can show the message.

The command does these steps:

1. Check the log folder. Write `index.html` and the first `progress.js`. Remove an old `recap-data.js`.
2. Open `index.html` in the default browser, unless `--no-open` is set.
3. Read the logs, then the git history, with progress.
4. Write `recap.json` and `recap-data.js`. Set the stage to `story`.
5. Render the PNG cards. Set the stage to `done`.
6. Print the paths and exit.

No process stays behind. An agent that runs the command gets an exit code and the paths, as before.

On a terminal, the command shows one progress line that it updates in place. Without a terminal, it prints one line for each stage.

## Part 3: ready for other people and their agents

- `--demo` makes a recap from built-in data and reads no log. Three sizes: `--demo` (a full year), `--demo sparse`, and `--demo tiny`. The layout test and the README images use them. No README image shows real data.
- `pyproject.toml` with the name `airecap`, no dependencies, and the `airecap` command. The web files and the stylesheet are package data.
- README: one image of the cards, one command, what the command reads, what stays private, the options, a section "For AI agents" with the exact command and the fields of `recap.json`, and answers for three cases: no Chrome, old logs gone, and the meaning of the estimate.
- The skill text matches the new command. The skill passes no `--no-open`, so the person sees the page.
- A run through `docs/publishing.md`, with a list of what remains for the owner. No push and no release.

The run through `docs/publishing.md` on 2026-12-02 found:

- Done: gitleaks finds no leak in the history. The commit check passes. The README, `PROJECT.json`, and `docs/` hold no machine name, private path, or real number from a log. The README follows the writing guide, and its images use the demo data only.
- For the owner: choose a license, add `LICENSE`, and name it in the README and in `pyproject.toml`. Copy the community files from the foundation template. Set the repository to public. Apply the GitHub settings in the checklist: the ruleset, the merge options, secret scanning with push protection, private vulnerability reporting, Dependabot, and pinned actions.

## Decisions for docs/decisions

1. **0004: a story page without a server.** Script files as the data channel. Alternatives: a loopback server (a process that must stay alive, a port, and a hang for agents), and a fake loading animation (not honest).
2. **0005: plain JavaScript and CSS with Biome.** One formatter and linter for both, pinned and run through `npx`. Alternatives: Prettier with ESLint and stylelint (three tools for two small files), and a framework (a build step and dependencies).

## Design references

Index searches on 2026-12-02:

- Transitions.dev, for the timing and the order of card transitions. Reference only: its license is commercial, so no code comes from it.
- Theme Toggle Effect, for the color blend between two views. Reference only: the repository has no license.
- The MonoDesk splash screen, for a loading view with one mark, one line, and one bar.

The music recaps stay the reference for the structure, as [the cards document](../../../docs/cards.md) describes. Skills to load before the work: `dataviz` for each chart, `animate` for each motion choice, `better-ui` for the icon alignment, and `better-typography` for the type sizes.

## Risks

- A browser can refuse local script files. Chrome, Safari, and Firefox allow them for files in the same folder. The page shows a clear message when the data does not arrive in 5 seconds after `story`.
- `webbrowser.open` can fail on a machine without a desktop. The command then prints the path and continues.
- The layout test needs Chrome. The CI image has Chrome. A machine without it skips the test and says so.

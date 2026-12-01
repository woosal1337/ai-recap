## 1. Demo data and layout checks

- [x] 1.1 Test that `--demo`, `--demo sparse`, and `--demo tiny` give a recap without a log folder
- [x] 1.2 Add the built-in demo data in three sizes and the `--demo` option
- [x] 1.3 Add the layout test: headless Chrome with `--dump-dom`, the five rules, the three demo sizes
- [x] 1.4 Run the layout test on the current cards and record each failure

## 2. Card fixes

- [x] 2.1 Fix the icon alignment with the `cap` unit, and keep each icon with its value
- [x] 2.2 Add the diff stat chip in green and red, and the stat chips, on the Shipped card
- [x] 2.3 Place the month letters of the weekly chart at the exact month starts
- [x] 2.4 Center the ring on the cover and keep its rays inside the card
- [x] 2.5 Make the wall of spines fill its area
- [x] 2.6 Enlarge the calendar, its legend, and the dial labels, and center the dial
- [x] 2.7 Label a project block only when the label fits
- [x] 2.8 Close the gap on the summary card
- [x] 2.9 Raise each text to the minimum size
- [x] 2.10 Render the 39 demo cards and the real cards, and look at each one at full size

## 3. Live page

- [x] 3.1 Test the progress file: stages, atomic write, and the error stage
- [x] 3.2 Write the progress file from the log reader, the git reader, and the PNG step
- [x] 3.3 Test that the command writes `index.html`, `progress.js`, and `recap-data.js`, and that `--no-open` opens no browser
- [x] 3.4 Set up Biome for the JavaScript and the CSS, and add its checks to `PROJECT.json`
- [x] 3.5 Build the page shell with the loading view
- [x] 3.6 Build the story view: scale, segments, timer, pause, keys, tap zones, and the address fragment
- [x] 3.7 Add the motion under the `play` class, and the reduced-motion path
- [x] 3.8 Build the all-cards view with the save links
- [x] 3.9 Show one progress line on a terminal, and one line for each stage without a terminal
- [x] 3.10 Open the page in a real browser during a real run, and check each control

## 4. Ready for other people

- [x] 4.1 Add `pyproject.toml` with the `airecap` command and the package data, and test `python3 -m build` or `uv build`
- [x] 4.2 Rewrite the README, with demo images only
- [x] 4.3 Update the skill, `AGENTS.md`, `docs/cards.md`, `docs/stack.md`, and `docs/quality.md`
- [x] 4.4 Write decisions 0004 and 0005
- [x] 4.5 Go through `docs/publishing.md` and list what remains for the owner

## 5. Verification

- [x] 5.1 Run `python3 tools/quality.py check`
- [x] 5.2 Run the recap on real logs, then look at each PNG card and at the page
- [x] 5.3 Get a fresh review of the diff, and fix what it finds
- [x] 5.4 Archive this change, so the specs match the code

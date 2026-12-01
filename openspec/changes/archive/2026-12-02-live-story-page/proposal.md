## Why

The owner reviewed the story cards and found defects: the icon tiles sit low next to the text, and the added and removed lines have no color. The page that shows the cards is a plain grid, and a person sees nothing while the command reads the logs. Before the project becomes public, a person and their agent must be able to run it and enjoy the result without help.

## What Changes

- Fix the card defects, and add layout checks so that these defects cannot return.
- Show the added and removed lines as a diff stat, in green and red.
- Replace the grid page with a story page: a loading screen with real progress, then the cards one at a time with transitions, then a view of all cards.
- Open the page when the command starts, so the person sees the progress.
- Add a demo recap from built-in data, for previews, tests, and README images.
- Add package metadata and a README that a person and an agent can follow.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `year-recap`: adds the live page, the story page, the demo recap, and layout rules for the cards.

## Impact

- New web files in `airecap/web/`: one HTML shell, one stylesheet, one script. Plain JavaScript and CSS, no library.
- New modules for the page and the progress file.
- New files in the output folder: `recap-data.js` and `progress.js`.
- The command opens the default browser, unless `--no-open` is set.
- One new tool for the checks: Biome, for the JavaScript and the CSS.

## Out of scope

- A local web server. The page reads its data from files next to it.
- The GitHub API.
- Readers for other AI tools.
- A push, a pull request, a release, or a license choice. The owner decides these.
- A display name or an avatar on the cards.

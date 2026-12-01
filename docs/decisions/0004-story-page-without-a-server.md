# 0004: A story page without a server

Date: 2026-12-02

## Context

The command reads the logs for 15 to 100 seconds. Before this change, a person saw one line in the terminal and then a plain grid of cards. The owner asked for a professional loading view, smoother transitions, and a page that plays the cards.
The page must show the real progress, not an animation that guesses. It opens from a `file://` address, and a browser does not allow `fetch` on such an address. The product promises no network call, and an agent that runs the command must get an exit code and the paths, with no process left behind.

## Decision

1. The command writes `index.html` first, with its CSS and JavaScript inline, and opens it unless `--no-open` is set.
2. The page gets its data from two script files next to it. `progress.js` calls `__airecapProgress` with the stage, the fraction, the counts, and an error message with its fix. `recap-data.js` calls `__airecapData` with the recap and the cards.
3. The command writes `progress.js` through a temporary file and `os.replace`, at most five times each second. The page loads it again every 300 ms with a new query string, until the stage is `done` or `error`.
4. The command exits when the PNG cards are done. It starts no server.

## Alternatives

- A server on the loopback interface. It needs a port and a process that stays alive, and an agent can hang on it.
- A loading animation with no real data. It is not honest, and it cannot show an error.
- One page written at the end. A person sees nothing while the command reads the logs.

## Consequences

- The page works the same when a person opens it after the command ended: it shows the loading view for 1.2 seconds and then the story.
- Chrome, Safari, and Firefox load script files from the same folder of a `file://` page. A browser that refuses them gets a clear message after 5 seconds.
- The output folder holds two more files, `progress.js` and `recap-data.js`. They follow the same privacy rules as `recap.json`.

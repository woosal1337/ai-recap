## ADDED Requirements

### Requirement: Show progress on a live page while the recap is made

When the command starts, it SHALL write `index.html` and SHALL open it in the default browser, unless `--no-open` is set. The page SHALL show the current stage and the real progress while the command reads the logs. The page SHALL get its data from files in the output folder. The command SHALL start no server and SHALL leave no process behind. When the command fails, the page SHALL show the error message and the fix.

#### Scenario: A person runs the command

- **WHEN** the command starts on a machine with a desktop
- **THEN** the browser shows the loading view with a stage and a progress bar before the logs are read

#### Scenario: An agent runs the command

- **WHEN** the command runs with `--no-open`
- **THEN** no browser opens, the command prints the paths, and it exits with code 0

#### Scenario: The command fails

- **WHEN** the log folder holds no reply for the year
- **THEN** `progress.js` holds the stage `error` with the message, and the open page shows it

#### Scenario: The page opens later

- **WHEN** a person opens `index.html` after the command ended
- **THEN** the page shows the loading view for a short time and then starts the story

### Requirement: Play the cards as a story

The page SHALL show one card at a time, scaled to the window, and SHALL move to the next card after a fixed time. A person SHALL be able to go to the next and the previous card, to pause, and to see all cards in one view, with the keyboard and with a pointer. The all-cards view SHALL give a link that saves the PNG file of each card. With `prefers-reduced-motion`, the page SHALL show each card in its final state and SHALL NOT move alone.

#### Scenario: Keyboard

- **WHEN** a person presses the right arrow on card 3
- **THEN** the page shows card 4

#### Scenario: Reduced motion

- **WHEN** the system asks for reduced motion
- **THEN** each card shows its final numbers at once, and the page waits for the person

#### Scenario: PNG cards

- **WHEN** the command renders the PNG cards
- **THEN** each PNG shows the final state of its card, with no part in the middle of a motion

### Requirement: Make a demo recap from built-in data

With `--demo`, the command SHALL make the recap from built-in data and SHALL read no log and no git history. The demo SHALL have three sizes: a full year, a sparse year, and a year with three replies.

#### Scenario: Demo run

- **WHEN** the command runs with `--demo` and no log folder exists
- **THEN** the command writes the page, `recap.json`, and the cards, and exits with code 0

### Requirement: Keep each card readable

On each card, no element SHALL reach outside the card, no text SHALL be under 32 px on the 1080 px card, each inline icon SHALL sit at the middle of the capital letters of its line, and the text SHALL NOT overlap the visual. These rules SHALL hold for the three demo sizes.

#### Scenario: A sparse year

- **WHEN** the logs cover seven weeks of the year
- **THEN** every visual fills its area, and no rule fails

#### Scenario: A full year

- **WHEN** the logs cover every month
- **THEN** no text and no visual reaches outside the card

## MODIFIED Requirements

### Requirement: Read local Claude Code logs for one year

The command SHALL read the Claude Code session logs in the given folder, `~/.claude/projects` by default, and SHALL count only the assistant replies whose local date falls in the given year. It SHALL count each API reply one time, also when the logs repeat it on split lines or in a copied session, and SHALL keep the largest token count of the repeated lines.

#### Scenario: A reply repeated across lines and files

- **WHEN** one reply appears on two lines of one session with output tokens 5 and 80, and again in a copied session
- **THEN** the recap counts one reply with 80 output tokens and counts its tool call one time

#### Scenario: Replies outside the year

- **WHEN** a reply has a local date in another year
- **THEN** the recap leaves it out of every number

#### Scenario: No log folder

- **WHEN** the log folder does not exist
- **THEN** the command writes nothing, prints the missing path, and exits with code 1

#### Scenario: No replies in the year

- **WHEN** the log folder holds no reply for the given year
- **THEN** the command writes no `recap.json` and no card, puts the error and the fix in `progress.js`, says that it found no replies, and exits with code 1

#### Scenario: A malformed line

- **WHEN** a line is not valid JSON, or a token field is not a whole number
- **THEN** the recap skips the line or counts the field as 0, and the run goes on

### Requirement: Write a fixed set of share cards

The command SHALL write `index.html`, `recap.json`, `recap-data.js`, `progress.js`, and thirteen PNG cards of 1080 by 1920 pixels, in a fixed order and layout for every person. A missing value SHALL show a dash. Before it writes the cards, the command SHALL remove the numbered card files of an earlier run in the same folder. The Shipped card SHALL show the added lines in green and the removed lines in red, each with its sign. When no Chrome or Chromium exists, the command SHALL still write the page and `recap.json`, and SHALL say how to get the PNG cards.

#### Scenario: A normal run

- **WHEN** the logs hold replies for the year and a Chrome binary exists
- **THEN** the folder holds `index.html`, `recap.json`, `recap-data.js`, `progress.js`, and `cards/01-cover.png` to `cards/13-summary.png`, and no other numbered card

#### Scenario: No browser

- **WHEN** no Chrome or Chromium exists
- **THEN** the command writes the page and `recap.json`, prints how to pass `--chrome`, and exits with code 0

# year-recap Specification

## Purpose

Make a year-in-review of a person's AI coding tool use from the local logs on their machine: one HTML page, a data file, and a fixed set of share cards, with no network call and no private text in the output.

## Requirements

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

### Requirement: Make no network call and keep private text out of the output

The command SHALL make no network call. The output SHALL hold no prompt text, no reply text, no file content, no file path, and no secret. Project names SHALL stay hidden as "Project 1" to "Project 5" unless the person asks to show them. An unknown model ID SHALL show as "Other model", and an unknown file extension as "Other".

#### Scenario: Private text in the logs

- **WHEN** the logs hold prompt text, reply text, an edited file path, and a project folder name
- **THEN** none of them appears in the HTML page or in `recap.json`

#### Scenario: Show project names

- **WHEN** the person passes `--show-projects`
- **THEN** the projects card and `recap.json` show the last part of each project folder

### Requirement: Estimate the spend from a dated price table

The recap SHALL estimate the spend from the token counts and a table of API list prices with a stated date. Each card that shows the spend SHALL call it an estimate. A reply from a model without a price SHALL count in the numbers, but not in the spend, and the spend card SHALL say how many such replies exist. When no reply has a price, the spend SHALL show a dash.

#### Scenario: Cost of one Opus 5.5 reply

- **WHEN** a reply on `claude-opus-5-5` has one million tokens of each kind: fresh input, 5-minute cache write, 1-hour cache write, cache read, and output
- **THEN** the estimate is $37.20

#### Scenario: Unknown model

- **WHEN** a reply names a model that is not in the price table
- **THEN** the recap counts the reply in `unpriced_replies` and adds nothing to the spend

### Requirement: Write a fixed set of share cards

The command SHALL write `index.html`, `recap.json`, `recap-data.js`, `progress.js`, and thirteen PNG cards of 1080 by 1920 pixels, in a fixed order and layout for every person. A missing value SHALL show a dash. The command SHALL first remove the numbered card files of an earlier run. Without Chrome or Chromium, the command SHALL still write the page and `recap.json`, and SHALL say how to get the PNG cards.

#### Scenario: Line changes

- **WHEN** the Shipped card shows added and removed lines
- **THEN** the added lines are green and the removed lines are red, each with its sign

#### Scenario: A normal run

- **WHEN** the logs hold replies for the year and a Chrome binary exists
- **THEN** the folder holds `index.html`, `recap.json`, `recap-data.js`, `progress.js`, and `cards/01-cover.png` to `cards/13-summary.png`, and no other numbered card

#### Scenario: No browser

- **WHEN** no Chrome or Chromium exists
- **THEN** the command writes the page and `recap.json`, prints how to pass `--chrome`, and exits with code 0

### Requirement: Run from a Claude Code skill

The repository SHALL hold a Claude Code skill that runs the same command when the person asks to make their AI recap.

#### Scenario: Skill request

- **WHEN** the person asks Claude Code to make their AI recap
- **THEN** the skill runs the command for the current year and reports the paths of the page and the cards

### Requirement: Read the local git history of the repos where AI worked

The command SHALL find the git repository of each working folder in the AI logs, and SHALL count the non-merge commits of the year whose author email matches a `user.email` setting of those repositories. It SHALL count each commit one time. It SHALL make no network call, and the output SHALL hold no repository name, email, file path, or commit message. With `--no-git`, the command SHALL skip this step.

#### Scenario: Own commits only

- **WHEN** a repository where AI worked holds one commit by the person and one commit by another author in the year
- **THEN** the recap counts one commit

#### Scenario: Commits on AI days

- **WHEN** the person made a commit on a day with an AI reply
- **THEN** the share of commits on AI days counts that commit, over the commits made between the first and the last day of the AI logs

#### Scenario: No git

- **WHEN** git is missing, or no repository holds a commit of the person
- **THEN** the Shipped card says that it found no commits, and the run goes on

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

### Requirement: Write one video of the story

When Chrome and ffmpeg exist, the command SHALL write `recap.mp4`, one H.264 video of 1080 by 1920 pixels that plays the thirteen cards in order with their motion. The video SHALL have the same size, frame rate, and timing on every machine. The all-cards view SHALL have one button that downloads the video. With `--no-video`, with `--no-png`, or without ffmpeg, the command SHALL write no video, and SHALL still write the page.

#### Scenario: A normal run

- **WHEN** the logs hold replies for the year, and Chrome and ffmpeg exist
- **THEN** the folder holds `recap.mp4` and `recap-video.js`, and the command prints the path of the video

#### Scenario: The save button

- **WHEN** a person opens the all-cards view after the run and clicks "Save video"
- **THEN** the browser downloads one MP4 file with the year in its name

#### Scenario: No ffmpeg

- **WHEN** ffmpeg is not on the machine
- **THEN** the command writes the page and the cards, says how to get the video, and exits with code 0

#### Scenario: The video is in work

- **WHEN** the page is open while the command renders the video
- **THEN** the button shows the progress and cannot be clicked

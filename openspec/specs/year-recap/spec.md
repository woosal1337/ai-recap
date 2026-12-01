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
- **THEN** the command writes nothing, says that it found no replies, and exits with code 1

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

The command SHALL write `index.html`, `recap.json`, and thirteen PNG cards of 1080 by 1920 pixels, in a fixed order and layout for every person. A missing value SHALL show a dash. Before it writes the cards, the command SHALL remove the numbered card files of an earlier run in the same folder. When no Chrome or Chromium exists, the command SHALL still write the HTML page and `recap.json`, and SHALL say how to get the PNG cards.

#### Scenario: A normal run

- **WHEN** the logs hold replies for the year and a Chrome binary exists
- **THEN** the folder holds `index.html`, `recap.json`, and `cards/01-cover.png` to `cards/13-summary.png`, and no other numbered card

#### Scenario: No browser

- **WHEN** no Chrome or Chromium exists
- **THEN** the command writes the HTML page and `recap.json`, prints how to pass `--chrome`, and exits with code 0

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

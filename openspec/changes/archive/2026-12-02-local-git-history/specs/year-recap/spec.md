## ADDED Requirements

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

## MODIFIED Requirements

### Requirement: Write a fixed set of share cards

The command SHALL write `index.html`, `recap.json`, and thirteen PNG cards of 1080 by 1920 pixels, in a fixed order and layout for every person. A missing value SHALL show a dash. Before it writes the cards, the command SHALL remove the numbered card files of an earlier run in the same folder. When no Chrome or Chromium exists, the command SHALL still write the HTML page and `recap.json`, and SHALL say how to get the PNG cards.

#### Scenario: A normal run

- **WHEN** the logs hold replies for the year and a Chrome binary exists
- **THEN** the folder holds `index.html`, `recap.json`, and `cards/01-cover.png` to `cards/13-summary.png`, and no other numbered card

#### Scenario: No browser

- **WHEN** no Chrome or Chromium exists
- **THEN** the command writes the HTML page and `recap.json`, prints how to pass `--chrome`, and exits with code 0

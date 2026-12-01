# 0003: Git data from local clones only

Date: 2026-12-02

## Context

The owner asked to add GitHub data to the recap, after a git recap card with commits, a streak, stars, the best month, the best day, and a rank against other developers.
The product promises no network call and no upload.

## Decision

1. Read the git history of the local clones of the repos where AI worked, with `git log`.
2. Count only the commits whose author email matches a `user.email` setting of those repos.
3. Keep counts and dates only: no repo name, email, path, or message.
4. Leave out stars, pull requests, reviews, and ranks. They need the GitHub API.

## Consequences

- The Shipped card can tie commits to AI days, which a cloud git recap cannot do.
- Commits in repos without an AI session are not in the recap.
- An opt-in GitHub API step, through the person's own `gh` login, needs a new decision, because it breaks the "no network call" promise.

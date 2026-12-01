## Why

The owner wants the recap to show what a person shipped, next to how they used AI, like the yearly git recaps do. The commits already sit in the local clones of the repos where AI worked.

## What Changes

- Read the local git history of the repos where AI worked, for the person's own commits of the year.
- Add a Shipped card after the projects card: commits, repos, lines, the share of commits on AI days, and AI co-authors.
- Show commits instead of sessions on the summary card.
- Add `--no-git` to skip the git step.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `year-recap`: reads local git history, and writes thirteen cards instead of twelve.

## Impact

- New module `airecap/git.py`. The command now runs `git`, if it exists. No new dependency.
- `recap.json` gets a `git` object.

## Out of scope

- The GitHub API: stars, pull requests, reviews, and a rank against other developers. That needs a network call, which the product does not make today.
- Repos where no AI session ran.

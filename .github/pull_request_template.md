## Change

Describe the new behavior, and why. Name anything left out on purpose.

- OpenSpec change: `openspec/changes/archive/<date>-<name>/`, or "none: small change"
- Issue: `#N`, or "none"

## Checks

List each check you ran and its result. A skipped check is not a pass.

- [ ] `python3 tools/quality.py check` passes.
- [ ] The product checks in `docs/quality.md` that this change touches pass. Name them.
- [ ] A fresh review of the diff found nothing left to fix.
- [ ] The code holds no comments. Any new entry in `quality.source_comments` was approved by the user.
- [ ] No AI agent is named in a commit, in this description, or in a changed file. The owner is the committer of every commit.
- [ ] No task ID, task status, or vault path is in a commit, in the branch name, in this description, or in a changed file.
- [ ] The change holds no secret and no private data: no token, personal email address, real IP address, or home path.
- [ ] The OpenSpec change is archived in this branch, or the change is small.
- [ ] The docs and `docs/decisions/` match the change.

# Agent guidance

To make a recap for a person, obey the section "For AI agents" in `README.md`. The rest of this file is for changes to the code.

Read `README.md`, `PROJECT.json`, and `docs/quality.md` before a change.
This file owns the guidance for every coding agent. `CLAUDE.md` imports it. Keep client files free of duplicate rules.

## Product contract

ai-recap makes a year-in-review of a person's AI coding tool use from the local logs on their own machine. It writes one HTML page with its data files `progress.js` and `recap-data.js`, `recap.json`, thirteen 1080 by 1920 PNG cards, and one video of the story, `recap.mp4`, with its download file `recap-video.js`. The page opens at the start, shows the real progress, and then plays the cards as a story. A person runs it with one command, or through the Claude Code skill in `skill/`. `--demo` makes the same output from built-in data.

Limits it must never cross:

1. No network call and no upload. The PNG step uses a local headless Chrome with all host names blocked.
2. No prompt text, file content, file path, or secret in any output.
3. Project names stay hidden unless the person passes `--show-projects`.
4. The cards keep one fixed order and layout for every person. A missing value shows a dash. A card never drops out.
5. The spend is always labeled an estimate, with the date of the price table.

## Architecture

| Module | Owns |
| --- | --- |
| `airecap/claude_code.py` | Reads `~/.claude/projects/**/*.jsonl` and gives one `Reply` for each unique API reply |
| `airecap/git.py` | Reads the local git history of the repos where AI worked and gives one `Commit` for each commit of the person |
| `airecap/prices.py` | The dated price table and the cost of one reply |
| `airecap/recap.py` | Turns replies into the yearly numbers, the top-5 lists, and the AI type, as plain JSON data |
| `airecap/demo.py` | Makes the replies and the commits of the demo recap from a fixed seed, in three sizes |
| `airecap/cards.py`, `airecap/cards.css` | Turns the JSON data into the 13 cards |
| `airecap/page.py`, `airecap/web/` | Writes the story page and its data file. `web/` holds the page shell, its CSS, and its JavaScript |
| `airecap/progress.py` | Writes `progress.js` for the page, and the progress line in the terminal |
| `airecap/png.py` | Finds a local Chrome and writes one PNG for each card |
| `airecap/film.py` | Renders the story to `recap.mp4`: frames from headless Chrome over a pipe, then ffmpeg |
| `airecap/__main__.py` | The command line |

Data flows one way: reader, then `recap.build`, then `cards.build`, then `page.data`, `png.render`, and `film.render`. Each step reports its progress to `Progress`. Only the readers open log files and run `git`. The page reads only the files next to it, and the PNG step never sets the `play` class, so a PNG card shows its final state. A new tool gets its own reader that gives the same `Reply` records. [The data sources](docs/data-sources.md) and [the cards](docs/cards.md) hold the formats and the rules.

<!-- BEGIN:foundation -->
## Workflow

Follow these steps for every change, in order. When a step does not apply, say so in your report.

1. **Task.** Find the task for this change on the vault board named in `PROJECT.json`. A spec change needs a task. Create one if none exists, as `board/README.md` in the vault describes. Set `status: in-progress` before you change files. A small change without a task needs none.
2. **Size.** A change is a *spec change* when it adds or changes behavior that a user, an API, a stored data shape, or a spec in `openspec/specs/` can observe, or when it adds a dependency. Everything else is *small*: a fix that restores specified behavior, a refactor, docs, or tooling.
3. **Spec.** For a spec change only, run `/openspec-propose`. Name the change with a short slug in lowercase, for example `saved-filters`. Stop after the proposal, and wait for the user to approve it, unless the request already approved the design. Then implement with `/openspec-apply-change`. Use `/openspec-explore` first when the problem is unclear.
4. **Branch.** Work on a branch created from an up-to-date `main`. Name it with the kind of the change and a slug in lowercase, such as `feat-saved-filters`. The kinds are `feat-`, `fix-`, `docs-`, `chore-`, `refactor-`, and `test-`. Never commit on `main`.
5. **Test first.** For a bug, first write a test that fails because of the bug. For new behavior, write the test from the spec scenario. Then write the smallest code that makes it pass.
6. **Verify.** Run `python3 tools/quality.py check`, and the product checks in `docs/quality.md` that the change touches. Then get a fresh review of the diff: `/code-review` in Claude Code, a reviewer subagent elsewhere. Fix what it finds. Remove each change the task does not need.
7. **Deliver.** Only when the request authorizes commits, pushes, or a pull request. Commit in small steps. A commit subject is one imperative sentence of at most 72 characters, with a capital first letter and without a period, such as "Add the mileage chart". The body says why the change is needed. It names no task. Archive the OpenSpec change with `/openspec-archive-change` on the same branch, so the specs match the code on `main`. Push the branch. Open a pull request with `gh pr create`, and fill in `.github/pull_request_template.md`. Wait for CI. Do not merge unless the user asks. To merge, run `python3 tools/quality.py merge <branch>` on `main`. It fast-forwards `main` to the reviewed branch and pushes it.
8. **Record.** Add an `## Activity` entry to the task with the result: the checks you ran, the branch, the commits, the pull request, and the CI state. The task links to the work. The repository never links to the task. Set `status: in-review` while the pull request is open. Set `status: done` and `completed` after it merges. Put follow-up work in a new task.

## Code standards

These rules are strict. [The code standards](docs/standards.md) give the reasons, the default tools for each language, and the sources.

- **Predefined stack.** A backend uses Python with FastAPI. A web app uses Next.js with React. A mobile app uses Expo with React Native. `docs/stack.md` holds the tools, the scaffold steps, the layout, and the rules of the stack of this project. Follow it for all new code. Do not replace a tool, add a second tool for the same job, or change the layout without the approval of the user.
- **Stack first.** A project of another kind has no predefined stack. Before its first code, and before a new language or framework enters any project, confirm the architecture, the frameworks, and the stack with the user. Then read the current official guidance and style guide for each choice, and record the choices in `docs/stack.md` with versions, dates, and sources. Write no product code before that.
- **One toolchain.** Each language gets a formatter, a linter, a type checker where one exists, and an unused-code check, set up before the first code. Use the defaults in `docs/standards.md`, or record why not.
- **Purpose.** Each file, type, and function serves a requirement of the task or the spec. Add nothing for later.
- **Reuse.** Search the codebase before you write. Extend what exists. Follow the patterns, the names, and the layout of the code around the change.
- **Design resources.** Index, with its MCP server `index`, is the first source for each design choice. Search it for inspiration before you design a page, a screen, or a flow. Search it before you choose or build a UI component, a template, a font, an icon set, a color palette, or a motion pattern. Pass the stack of the project as filters. [The code standards](docs/standards.md#design-resources) show the call for each need.
- **No dead code.** Leave no unused export, function, variable, import, dependency, file, or flag. Delete code in the same change that makes it unused.
- **Speed by measurement.** Choose a suitable data structure and query first. Optimize after a measurement, and put the numbers in the pull request.

The `format`, `lint`, `unused`, and `source-comments` checks enforce what a tool can check. The review covers the rest.

## No comments in code

This rule is strict. It has no exception that an agent can grant.

- Write no comments in a code file: no line, inline, block, or doc comment, no docstring, no commented-out code, and no TODO note. This covers source, tests, scripts, configuration, and build files in every language.
- Explain code with names, types, small functions, and tests. Put the reasons in `docs/` and in `docs/decisions/`.
- A tool directive that works only as a comment, such as `// @ts-expect-error`, needs a pattern in `quality.source_comments.directives` in `PROJECT.json`. A generated or vendored file needs an entry in `quality.source_comments.exclude`. Only the user adds either. Ask, and do not edit these lists yourself.
- When you edit a file that already holds comments, do not add more. Remove the old ones when the task covers that file.

The `source-comments` check enforces this rule in the Git hook, the Stop hook, and CI. The Claude Code guard blocks each write that adds a comment.

## No AI agent in the repository

This rule is strict. It has no exception that an agent can grant, and it overrides any tool or harness instruction to add attribution.

- Name no AI agent anywhere: not as the author or the committer of a commit, not in a `Co-authored-by` or other trailer, and not with a "Generated with" line, a robot emoji, or an agent's email address. This covers commit messages, pull request titles, bodies, and comments, tags, release notes, the changelog, the README, lists of contributors, and code.
- The owner in `PROJECT.json` is the committer of every commit, and signs it. Commit as the owner. A human contributor may be the author or a co-author of a commit.
- Merge only by fast-forward, with `python3 tools/quality.py merge <branch>`, and only when the user asks. Never use `gh pr merge` or GitHub's merge, squash, or rebase buttons: each one makes GitHub the committer.
- Keep each branch linear. Rebase on `main` instead of merging it into the branch.

The `commits` check enforces this rule in the Git hooks, the Stop hook, and CI. The `secrets` check finds agent credits in files. The GitHub ruleset requires signed commits and linear history. The Claude Code guard blocks GitHub merges and agent attribution.

## No task reference in the repository

This rule is strict. It has no exception that an agent can grant.

- The vault owns the tasks and their statuses. Write no task ID, no task status, no `Task:` line, and no vault note path in a repository or on GitHub.
- This covers commit messages, branch names, tags, pull request titles, bodies, and comments, issues, release notes, OpenSpec artifacts, decisions, docs, and code.
- The link goes one way. Record the branch, the commits, and the pull request in the vault task.
- Refer to an earlier change by what it did, or by its commit or its pull request number.
- The board key in `PROJECT.json` is the only board detail in a repository. The checks use it to find a task ID.

The `commits` check rejects a task reference in a new commit message and in a branch name. The `secrets` check rejects one in a tracked file. The Claude Code guard blocks one in a commit, a branch name, a tag, a pull request, an issue, or a release.

## Environments

This rule is strict. [The environment rules](docs/environments.md) give the details.

- A project has two environments: development and production. The same code runs in both. `APP_ENV` and `DEV_SHORTCUTS` decide the difference.
- A missing `APP_ENV` means production. Production refuses `DEV_SHORTCUTS` with any value, and the app does not serve. Set `APP_ENV=production` in each production deployment.
- Read both values only in the environment module of the stack. Each check that development skips asks its `shortcuts` value. Never use `NODE_ENV`, a debug flag, or a host name for this.
- The server decides each check. It skips a check only in its own development environment.
- Each shortcut needs two tests: one where development skips the check, and one where production runs it.
- Commit `.env.development` with development values only. A secret or a production value never goes into Git.

## Secrets and private data

This rule is strict too.

- Commit no secret: no token, key, password, or credential, also not in a test or an example. Read secrets from the environment.
- Commit no private data: no personal or work email address, no IP address of a real machine, no home directory path, and no name of a private machine, person, or project. Use `example.com` addresses, the documentation range `192.0.2.0/24`, and `~` paths.
- When a check reports a value, remove the value. Do not add an allowlist entry to `.gitleaks.toml` yourself. Ask the user.
- A secret that reached a commit is leaked, also after a later commit removes it. Stop, tell the user, and name the secret to rotate.

The `secrets` check runs gitleaks on the staged changes and on the history, in the commit hook, the Stop hook, and CI.

## Rules

- Report local checks, CI results, commits, pushes, pull requests, and deployments as separate facts. Never report a check you did not run. A skipped check is not a pass.
- Never bypass a gate. Do not use `--no-verify`, force push, push to `main`, or skip or delete a failing test. Fix the cause, or stop and tell the user.
- Record each lasting decision in `docs/decisions/` as the next numbered file. A decision is a choice with a reason and a consequence.
- Keep secrets out of Git. Use the `secret` CLI: `secret ls WORDS` to find one, `secret run NAME -- COMMAND` to use one.
- Keep heavy data outside Git, in the `work` path from `PROJECT.json`.
- Write Markdown, the README, the changelog, commits, and pull requests as [the writing guide](docs/writing.md) describes.
- Before a repository becomes public, follow [the publishing checklist](docs/publishing.md).

## Vault

The Obsidian vault `base` owns task state and durable knowledge. The user's own agent settings give its location. A repository never names it. Read its `CLAUDE.md` before you add a note other than a task. When the vault is not on this machine, give the user the task update in your report.

- Read any note except those in `notes/keys/`.
- Change a note only with a targeted edit: the frontmatter fields, and new `## Activity` entries at the end of a task.
- Create a note only at a new path, from its template.
- Never delete, move, rename, or overwrite a note. To retire a task, set `status: cancelled` or `archived: true`.
- Never open, print, or search `notes/keys/`. Search a vault subfolder, not the vault root.

`tools/agent_hooks.py` blocks each of these in Claude Code. Other agents must follow them without a hook.

## After each clone

1. Run `python3 tools/quality.py hooks-install`.
2. Install the OpenSpec CLI at the version in `PROJECT.json`: `npm install -g @fission-ai/openspec@<version>`.
<!-- END:foundation -->

# Quality gates

Run `python3 tools/quality.py check` before completing a change.
The runner reads ordered command arrays from `PROJECT.json` and stops on the first failure.
The checks `spec`, `secrets`, `format`, `source-comments`, `lint`, `markdown`, `unused`, `test`, and `commits` must exist, with the IDs in `quality.required`. An absent required check fails the runner. A skipped check is not a pass.

## Gates

| Gate | Command |
| --- | --- |
| Spec | `openspec validate --all --strict` with OpenSpec 2.0.0, through `npx` |
| Format | `ruff format --check tools airecap tests` with Ruff 0.17.4, through `uvx` |
| Lint | `ruff check tools airecap tests` with Ruff 0.17.4, through `uvx` |
| Web | `biome check --error-on-warnings` with Biome 2.6.9, through `npx`, for the JavaScript and the CSS in `airecap/` and `tests/` |
| Types | `mypy tools airecap` with mypy 2.4.1, through `uvx` |
| Markdown | `markdownlint-cli2` 0.24.1 with `.markdownlint-cli2.jsonc`, through `npx` |
| Unused code | `vulture tools airecap` with vulture 2.16, through `uvx` |
| Source comments | `python3 tools/check-source-comments.py` |
| Tests | `python3 -m unittest discover -s tests -t .` for the product |
| Tool tests | `python3 -m unittest discover -s tools/tests` for the foundation tools, under the ID `tools-test` |
| Commits | `python3 tools/check-commits.py` |
| Secrets | `python3 tools/check-secrets.py`, with gitleaks 8.30.1 |

A project that starts from this template replaces `format`, `lint`, `types`, `unused`, and `test` with the commands of its stack. With a predefined stack, the new-project command does that, and it keeps the commands above under IDs that start with `tools-`. Install the same toolchain in the `Prepare the selected toolchain` step of `.github/workflows/checks.yml`.

[The code standards](standards.md) list the default tools for each language, and sample checks for common stacks.

## Product check

Run the recap on real logs after a change to a reader, the numbers, the cards, or the page. Then look at each PNG card at full size, and at the page in each view.

```bash
python3 -m airecap --year 2026 --no-open --out /tmp/ai-recap-check
python3 -m airecap --demo sparse --no-open --out /tmp/ai-recap-demo
```

`tests/test_layout.py` renders the cards of the three demo sizes in headless Chrome and checks the layout rules in [the cards document](cards.md#layout-rules). It runs in the `test` gate. Without Chrome or Chromium it skips and prints that it skipped, and a skipped test is not a pass.

## Enforcement

| Layer | Runs | Effect |
| --- | --- | --- |
| Git `pre-commit` hook | Each commit | Runs `quality.py check`. |
| Git `commit-msg` hook | Each commit | Rejects attribution in the message, an identity other than the owner, and unsigned commits. |
| Git `pre-push` hook | Each push | Runs the project `test` command and the `commits` check. |
| CI `checks` job | Each pull request, and each push to `main` | Runs `quality.py check`. |
| Branch ruleset `main` | Each push to `main` | Requires a passing `checks` job on the pushed commit, signed commits, and linear history. Blocks force pushes and deletion. |
| Claude Code `PreToolUse` | Each tool call | `agent_hooks.py guard` blocks hook bypass, force pushes, commits on `main`, pushes to a published `main`, GitHub merges, attribution in commits and pull requests, and vault deletes, moves, overwrites, root searches, and secret reads. |
| Claude Code `attribution` | Each commit and pull request | Turns off Claude Code's co-author trailer, pull request footer, and session link. |
| Claude Code `Stop` | Each time the agent finishes | `agent_hooks.py stop` runs `quality.py check` when the working tree changed since the last run. A failure makes the agent continue. Each failing state is reported once, so a turn without changes cannot loop. |
| Claude Code `SessionStart` | Each session | `agent_hooks.py session` reports missing Git hooks, and a missing or different OpenSpec CLI. |
| Claude Code `permissions.deny` | Each read or edit | Denies `notes/keys/` in the vault, also when the guard cannot run. |

The Git hooks, CI, and the ruleset apply to every agent and every person. The Claude Code hooks apply only to Claude Code.
The guard fails open: when it cannot run, Claude Code continues, and the Git hooks, CI, and ruleset still apply.
The first commit and the first push of `main` pass the guard, so a new repository can start.

Install both Git hooks after each clone with `python3 tools/quality.py hooks-install`.
Apply the ruleset once per repository: `gh api -X POST repos/<owner>/<name>/rulesets --input .github/rulesets/main.json`.
Set the merge options once per repository: `gh repo edit --enable-squash-merge=false --enable-rebase-merge=false --delete-branch-on-merge`. Linear history already blocks the merge-commit button, and GitHub deletes each merged branch.

## Secrets and private data

`tools/check-secrets.py` runs gitleaks with its default secret rules and the rules in `.gitleaks.toml`. It scans the staged changes, then every commit that `HEAD` reaches. It reads `.gitleaks.toml` from the default branch of `origin` once that branch holds the file, so a branch cannot loosen its own rules. It ignores `gitleaks:allow` marks.

| Rule | Finds | Passes |
| --- | --- | --- |
| Default rules | Tokens, keys, and credentials of known services | Nothing |
| `private-email` | An email address | `example.com`, `example.org`, `example.net`, and `.example` addresses, `noreply` addresses, the owner's commit address, and file names such as `logo@2x.png` |
| `private-ip-address` | An IPv4 address | The loopback and unspecified addresses, the documentation ranges `192.0.2.0/24`, `198.51.100.0/24`, and `203.0.113.0/24`, the resolvers `1.1.1.1` and `8.8.8.8`, and lines with a version number, a browser version, or SVG path data |
| `private-home-path` | A path under `/Users/` or `/home/` | Service accounts such as `runner` and `node` |
| `agent-attribution` | A line in a file that credits an AI agent | Nothing |

The privacy rules skip lockfiles. The secret rules still scan them. The tests and the specs of the rules themselves may name agents and email addresses.

The check also reads each tracked text file up to 2 MB, its path, and the target of each symbolic link, for a task ID of the board in `PROJECT.json`. `KEY-12` in capital letters matches at each place. `key-12-` in small letters matches as the start of a slug. The check reads `board.key` from the default branch of `origin`, or from the working tree when that branch has none. With no key, it prints a notice and finds no task ID. Decision 0009 in the foundation template records the rule. The vault task names the branch, the commits, and the pull request. The repository names no task.

- No rule finds a task ID of another board, or a task status in plain words. Read each diff for those.
- Only the user adds an allowlist entry, in a reviewed pull request. The entry takes effect after that pull request merges.
- No rule can find a private name or a hostname. Read each diff for those.
- A secret in an old commit fails the check until the history is rewritten. Rotate the secret in every case.
- An adopting repository with old findings records them once with `--report-path`, and passes that file with `--baseline-path`.
- Install gitleaks with `brew install gitleaks`. CI installs version 8.30.1 and verifies its checksum. gitleaks takes security patches only. Betterleaks, from the same author, reads the same rule file.

## Commit identity

No AI agent is named in a commit, and the owner in `PROJECT.json` is the committer of every commit. Decisions 0003 and 0004 in the foundation template record the rule. `tools/check-commits.py` reads every commit from `HEAD`, or from the ref being pushed in the pre-push hook. It skips the commits up to `quality.commits.since` when that is set. It reads `owner` and `since` from the default branch of `origin`. A branch's own `since` counts only when it names a commit already on that branch. A commit fails when:

1. its author or its committer is an AI agent, by name or by email address;
2. its message names an AI agent: in a `Co-authored-by` or other trailer, in a line that starts "Generated", "Created", "Written", or "Made" with an agent's name, with a robot emoji, or with an agent's email address;
3. its committer is not the owner, by name and email;
4. it has more than one parent;
5. it has no good signature, on a machine with an SSH allowed signers file. In CI the GitHub ruleset checks signatures instead;
6. its subject is longer than 72 characters, starts with neither a capital letter nor a digit, ends with a period, or is followed by a line that is not empty. A `Revert` or a `Merge` subject may be longer. A `fixup!` or `squash!` commit fails: amend the commit, or squash it in a rebase;
7. it is new on its branch, and its message holds a task reference: a line that starts with `Task:`, or a task ID of the board in `PROJECT.json`. The commits that the default branch of `origin` already holds are not checked for this. The check also fails when the name of the current branch, or of the pull request branch in CI, holds a task ID.

A human contributor may be the author or a co-author of a commit.

With `--message FILE`, the `commit-msg` hook checks the new message, the identity that will commit, and `commit.gpgsign`. It also checks the branch. The name is one of `feat-`, `fix-`, `docs-`, `chore-`, `refactor-`, and `test-` with a slug, such as `feat-add-parser`. A name with a task ID fails. The default branch, named by `github.default_branch` in `PROJECT.json`, takes only the first commit of a project.

### Contributions

Rules 3 to 5 and the branch rules are skipped in contribution mode. The owner rebases a contributor's commits before the merge, which makes the owner their committer and signs them. The check is in contribution mode in a clone whose `origin` is not the project's repository, and in CI for a pull request from a fork. It prints a notice in that mode.

### Merging

GitHub has no fast-forward merge, and its merge, squash, and rebase methods each make GitHub the committer. Merge with `python3 tools/quality.py merge <branch>` on a clean `main`. The command:

1. fetches `origin`;
2. fast-forwards `main` to `origin/main`, then to `origin/<branch>`, and stops if either is not a fast-forward;
3. runs the `commits` check;
4. pushes `main`, which GitHub accepts only when the commit passed its `checks` job.

GitHub then marks the pull request as merged and deletes its branch. When `main` has moved on, rebase the branch, push it with `--force-with-lease`, and wait for CI again.

An adopting repository with older attribution sets `quality.commits.since` to its last commit before adoption.

### Known limits

- `git cherry-pick` and `--cleanup=verbatim` skip parts of the `commit-msg` hook. The pre-push hook and CI still read the commit.
- The required check accepts only the GitHub Actions app (ID 15368). But the workflow runs from the branch under test, so a branch can weaken it. Review changes to `.github/` and `tools/` in every pull request.
- GitHub cannot tell an agent's push from the owner's. The merge command stays with the owner through `AGENTS.md` alone.
Read [pre-commit's hook documentation](https://pre-commit.com/) for hook installation and stages.

## Source comment policy

Code files hold no comments: no line, inline, block, or doc comment, no docstring, and no commented-out code. The rule is strict, and decision 0002 in the foundation template records it.

Four layers enforce it:

1. The Claude Code guard blocks a Write, Edit, or MultiEdit that adds a comment to a code file in the project.
2. The Stop hook runs the checks before the agent finishes.
3. The Git `pre-commit` hook runs the checks before each commit.
4. CI runs the checks on each pull request.

`tools/check-source-comments.py` lists the tracked and the untracked files with `git ls-files`. Each file is a document, an asset, an exclusion, or code. Code goes to the lexer for its language. A file of any other type fails the check.

| Files | Comments it finds |
| --- | --- |
| `.py`, `.pyi` | `#` comments, and every statement that is only a string: docstrings, attribute docstrings, and code commented out in quotes. Through Python `tokenize`, so newer syntax does not break the check on an older Python. |
| `.js`, `.mjs`, `.cjs`, `.jsx`, `.ts`, `.mts`, `.cts`, `.tsx` | `//` and `/* */`. It skips strings, template literals, and regular expression literals, and tells a regular expression apart from division, `/>`, and `</`. |
| `.json`, `.jsonc`, `.json5`, `Package.resolved` | `//` and `/* */` |
| `.rs` | `//`, `///`, and nested `/* */`. It skips raw strings, byte strings, and character literals, and tells lifetimes apart from them. |
| `.swift` | `//` and nested `/* */`. It skips multi-line and raw strings. |
| `.go`, `go.mod`, `go.work` | `//` and `/* */`. It skips raw strings. |
| C, C++, Objective-C, Java, Kotlin, C#, Dart, Scala, Gradle, Groovy, Protocol Buffers, Zig, `.xcconfig`, `.strings`, and shaders (`.glsl`, `.vert`, `.frag`, `.wgsl`, `.hlsl`, `.metal`) | `//` and `/* */` |
| `.css` | `/* */` |
| `.scss`, `.sass`, `.less` | `//` and `/* */`. A protocol-relative `url(//…)` is not a comment. |
| Shell files, `.conf`, `Dockerfile`, `*.Dockerfile`, `Containerfile`, `Makefile`, `.mk`, `.env*`, `env.example`, `.kamal/secrets*`, `requirements*.txt`, `requirements/*.txt`, `dev-requirements.txt` and other common pip prefixes, `*-requirements.in`, `constraints*.txt` | `#` at the start of a word. It skips quotes, quotes nested in `$(…)`, `$#`, `${#…}`, arithmetic, and heredoc bodies. |
| `.vue`, `.svelte`, `.astro` | `<!-- -->` in the template, each `{…}` template expression as JavaScript, each `<script>` block as JavaScript, each `<style>` block as CSS or, by its `lang`, as SCSS, Sass, or Less, and Astro frontmatter as JavaScript |
| `.prisma` | `//`, `///`, and `/* */` |
| `.graphql`, `.gql`, `.graphqls` | `#`. Descriptions in `"""` are schema text, not comments. |
| `.tf`, `.tfvars`, `.hcl` | `#`, `//`, and `/* */`. It skips strings and heredocs. |
| `.rb`, `.rake`, `.gemspec`, `.podspec`, `.ru`, `Gemfile`, `Rakefile`, `Brewfile`, `Podfile`, `Fastfile`, and other Ruby files by name | `#`, and `=begin` … `=end` blocks. It skips strings and heredocs. |
| `.php` | `//`, `#`, and `/* */`. Attributes that start with `#[` are code. It skips strings, heredocs, and nowdocs. |
| `.lua`, `.luau` | `--`, and `--[[ … ]]` blocks at any level. It skips long strings. |
| `.ps1`, `.psm1`, `.psd1` | `#` and `<# … #>`. It skips strings and here-strings. |
| `.mmd`, `.mermaid` | Whole lines that start with `%%`. A `%%{…}%%` directive is configuration. |
| `.scm` tree-sitter queries | `;` |
| `.rc` Windows resources | `//` and `/* */` |
| `.iss` Inno Setup | Whole lines that start with `;` or `//` |
| Extensionless files with a `#!` line | Read as the interpreter's language: shell, Python, JavaScript (`node`, `bun`, `deno`, `tsx`), Ruby, Lua, or PowerShell. Another interpreter, or no `#!` line, fails the check. |
| `.yml`, `.yaml` | `#` after a space or at the start of a line. It skips quotes and block scalars, and reads each `run:` block scalar as shell. |
| `.toml` | `#`. It skips basic, literal, and multi-line strings. |
| `.sql` | `--` and `/* */` |
| `.html`, `.htm`, `.xml`, `.plist`, `.xsd`, `.entitlements`, `.xcprivacy` | `<!-- -->`, and the comments in `<script>` and `<style>` blocks |
| `.xcstrings`, `.storekit` | `//` and `/* */`, as JSON |
| `.ini`, `.cfg`, `.editorconfig`, `.npmrc`, `.gitmodules`, `.desktop`, and systemd units (`.service`, `.timer`, `.socket`, `.target`, `.mount`, `.path`) | Whole lines that start with `#` or `;` |
| `.properties` | Whole lines that start with `#` or `!` |
| `.gitignore` and other ignore files, `.gitattributes`, `CODEOWNERS`, version files | Whole lines that start with `#` |

A `#!` shebang on line 1 is an interpreter line, not a comment.

Documents, data, and assets are not checked: Markdown and text, PDF, office files, CSV, JSON Lines (`.jsonl`, `.ndjson`), logs, lockfiles (`*.lock`, `go.sum`), images, fonts, audio, video, public keys and certificates (`.pub`, `.pem`, `.crt`, `.cer`), `LICENSE`, `NOTICE`, `THIRD_PARTY*`, `.gitkeep`, `py.typed`, and `.agents/skills/.openspec-target`, which OpenSpec generates. Files that Xcode generates are not checked either: `.pbxproj`, `.xcscheme`, `.xcworkspacedata`, `.xcsettings`, `.storyboard`, and `.xib`.

The guard does not check a file that Git ignores, such as `.env.local`, because the gate never sees it.

### Project exceptions

`quality.source_comments` in `PROJECT.json` holds the only exceptions. Only the user adds an entry. The gate and the guard read the lists from `origin/main` once `main` defines them, so a branch cannot widen them for itself. Add a new exception in its own pull request, before the code that needs it.

| Key | Holds |
| --- | --- |
| `directives` | Regular expressions. A comment passes only when one of them matches all of it, for example `// @ts-expect-error` or `//go:build .+`. |
| `exclude` | Glob patterns for generated or vendored files, for example `next-env.d.ts`. |

Record the reason for each entry below. This repository has none.

### Known limits

- The checker is a lexer per language, not a full parser. A project can replace the argv of its `source-comments` check with a stricter tool, such as the TypeScript compiler.
- Among YAML block scalars, only `run:` blocks are scanned, and always as POSIX shell.
- A `run:` value in quotes on one line is not scanned. Text under a `run:` key in a YAML file that is not a workflow is read as shell.
- The write-time guard covers the Write and Edit tools. A file written through a shell command is checked when the agent finishes, at the commit, and in CI.
- JSX text that holds `//` after a character other than `:` is read as a comment. Move the text into a string.
- A template literal nested inside another one can hide a comment from the lexer.
- A Python string statement that shares its line with other code after `;` is not reported.
- A PHP file is read as PHP throughout, so a `//` in HTML outside `<?php … ?>` counts as a comment.
- Ruby regular expression and `%` literals are not modeled, so a `#` inside one counts as a comment.
- PowerShell treats `#` inside a bare word as text. The lexer treats it as a comment.
- Ruby `?#` character literals count as comments.
- A heredoc counts only when its end marker stands alone on a later line. An opener inside a string or a comment can still hide the lines up to that marker.
- An apostrophe in markup inside a `{…}` template expression can hide a comment later in that expression.
- Comments in the Pascal `[Code]` section of an Inno Setup file (`{ }`, `(* *)`, and `//` after code) are not reported.
- Vue `<i18n>` and `<docs>` blocks, and `lang="stylus"` style blocks, are read as template text.
- LaTeX (`.tex`, `.bib`) has no rule, because it is document source. Exclude it in the project, or add a rule.
- Project data without a known type, such as model registry manifests, belongs in the project's `exclude` list.

## Product validation

List the product checks of this project here: the builds, the integration tests, and the manual checks.
The foundation tools have their own tests:

- `tools/tests/test_agent_hooks.py` runs each guard rule against a real temporary Git repository, and the stop check against a real `quality.py`.
- `tools/tests/test_check_source_comments.py` checks a comment in each language family, comment markers inside literals, directives, exclusions, documents, and an unknown file type.

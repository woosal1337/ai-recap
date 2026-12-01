# Data sources

This document gives the local log formats that the recap reads, and the plan for the other tools.
The facts were checked on 2026-12-01.

## Claude Code

The recap reads every `*.jsonl` file under `~/.claude/projects/`.
Each folder there is one working folder. Each file is one session.
Subagent runs have their own files in `<session>/subagents/`.

### Records

Each line is one JSON record. The recap reads only lines with `"type": "assistant"`.

| Field | Use |
| --- | --- |
| `timestamp` | The time of the reply, in UTC. The recap converts it to local time. |
| `message.model` | The model ID, such as `claude-opus-5-5`. A `[1m]` suffix and a date suffix are removed. `<synthetic>` replies are skipped. A model ID that is not a Claude model name shows as "Other model". |
| `message.id` and `requestId` | The key of one API reply. See [Dedupe](#dedupe). |
| `message.usage.input_tokens` | Fresh input tokens. |
| `message.usage.cache_creation.ephemeral_5m_input_tokens` | Cache writes with the 5-minute TTL. |
| `message.usage.cache_creation.ephemeral_1h_input_tokens` | Cache writes with the 1-hour TTL. Without the `cache_creation` object, `cache_creation_input_tokens` counts as 5-minute writes. |
| `message.usage.cache_read_input_tokens` | Cache reads. |
| `message.usage.output_tokens` | Output tokens, thinking included. |
| `message.usage.speed` | `fast` for fast mode. |
| `message.content[].type == "tool_use"` | The tool `name` and `id`. For an edit tool, only the file extension of `input.file_path`. |
| `sessionId` | The session. |
| `isSidechain` and `agentId` | A subagent reply. |
| `cwd` | The working folder. Only its last part becomes the project name. |

A token field that is not a positive whole number counts as 0. A file that cannot be read is skipped.

The recap never reads `user` records, text blocks, tool inputs other than the edit path, or tool results.

### Dedupe

Claude Code writes one line for each content block of a reply. Each line repeats the usage of the reply.
A resumed or forked session copies old replies into a new file.
On one test machine, 351,840 assistant lines held 117,913 unique replies.

The rules:

1. The key of a reply is `message.id` plus `requestId`.
2. For one key, take the largest value of each token field. An early streaming line can hold a partial `output_tokens`.
3. Count each tool call one time, by its `tool_use` ID.

### Retention

Claude Code removes old transcripts. The `cleanupPeriodDays` setting in `~/.claude/settings.json` sets the number of days.
On one test machine the oldest log was from 2026-10-15, so its 2026 recap covers 15 Oct to 1 Dec.
The cover card shows the months that hold logs, so a reader sees the gap.

## Local git

The recap also reads the git history of the repos where AI worked. It makes no network call.

1. Take each distinct `cwd` of the Claude Code replies.
2. Find its repository with `git rev-parse --git-common-dir --show-toplevel`. Worktrees of one repository count as one.
3. Collect the `user.email` values of these repositories. These are the author emails of the person.
4. Run `git log --all --no-merges --numstat` for the year and these authors, in each repository.
5. Count each commit hash one time.

| Field | Use |
| --- | --- |
| `%H` | The commit hash, for the dedupe only |
| `%at` | The author time, in local time for the year, the week, the month, and the weekday |
| `Co-authored-by` trailers | True when one names an AI tool. The names are not kept. |
| `--numstat` | Lines added and removed. Binary files count 0. |

The git step does not read GitHub. Stars, pull requests, reviews, and a rank against other developers need the GitHub API, so they are not in the recap.

## Cost

The cost is an estimate. It multiplies the token counts by the public API list prices.
A Pro, Max, Team, or Enterprise plan bills differently, so the cards call it an estimate.

The price table is in `airecap/prices.py`. It holds the Anthropic API prices of 2026-11-03, from <https://platform.claude.com/docs/en/about-claude/pricing>.

| Token kind | Price |
| --- | --- |
| Fresh input | The input price |
| Cache write, 5-minute TTL | 1.25 times the input price |
| Cache write, 1-hour TTL | 2 times the input price |
| Cache read | The cache-read price of the model, for example $0.20 per million for Opus 5.5 |
| Output | The output price |

Extra rules:

- Fast mode costs 2 times the standard price on Opus 5.5, Opus 5, Opus 4.8, Fable 5.2, and Mythos 5.2.
- Haiku 5.5 costs 5 times more when the prompt holds more than 100,000 tokens.
- A model that is not in the table gets no price. The recap counts these replies in `unpriced_replies`.
- Batch prices, Priority Tier, partner platforms, and long-context prices of older models are not in the table.

Update the table and `AS_OF` together when the prices change.

## Other tools

Each tool gets its own reader module next to `airecap/claude_code.py`. Each reader gives the same `Reply` records, so the cards stay the same.

| Tool | Where | Tokens and model | Cost stored | Notes |
| --- | --- | --- | --- | --- |
| Codex CLI | `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`, also `archived_sessions/` | `event_msg` with `payload.type == "token_count"`: `info.last_token_usage` per request. Model and `cwd` in `turn_context`. Newer builds also write `token_usage_record`. | No | Use `last_token_usage`. Do not add the running totals. A rollout can be `.jsonl.zst`. Newer builds keep a thread index in `~/.codex/state_*.sqlite`. |
| Gemini CLI | `~/.gemini/tmp/<project>/chats/session-*.jsonl`, older `.json` | `tokens {input, output, cached, thoughts, tool, total}` and `model` on each `gemini` message | No | Gemini CLI deletes chats older than 30 days by default. |
| OpenCode | `~/.local/share/opencode/opencode.db` (1.2 and later), `storage/message/` before | Tokens, `cost`, and model per message and per session | Yes | Read both forms. |
| Pi | `~/.pi/agent/sessions/` | `usage {input, output, cacheRead, cacheWrite, cost}` and `model` on each assistant message | Yes | |
| Cline and Roo Code | `<editor>/User/globalStorage/saoudrizwan.claude-dev/tasks/<id>/ui_messages.json` | `api_req_started` with `tokensIn`, `tokensOut`, `cacheWrites`, `cacheReads`, `cost` | Yes | |
| GitHub Copilot CLI | `~/.copilot/session-state/*/events.jsonl` | `inputTokens`, `outputTokens`, cache fields, model | No | Fields come from ccusage only. |
| Zed agent | `threads/threads.db` in the Zed data folder | zstd JSON with `cumulative_token_usage` and the model | No | Needs zstd. |
| Goose | `sessions.db` | Accumulated input and output tokens, model | No | |
| Aider | `.aider.chat.history.md` in each repository | Rounded `Tokens:` and `Cost:` lines | Yes, rounded | Optional `--analytics-log` has exact counts. |
| Cursor | `state.vscdb`, `~/.cursor/` | None on disk | No | Show activity only, or import the dashboard CSV. |

Sources:

- Codex: <https://github.com/openai/codex/blob/main/codex-rs/protocol/src/protocol.rs>, <https://github.com/openai/codex/blob/main/codex-rs/rollout/src/recorder.rs>
- Gemini CLI: <https://github.com/google-gemini/gemini-cli/blob/main/packages/core/src/services/chatRecordingService.ts>, <https://github.com/google-gemini/gemini-cli/blob/main/packages/cli/src/config/settingsSchema.ts>
- OpenCode: <https://github.com/anomalyco/opencode/blob/dev/packages/core/src/session/sql.ts>
- Pi: <https://github.com/badlogic/pi-mono/blob/main/packages/coding-agent/docs/sessions.md>
- Cline: <https://github.com/cline/cline/blob/main/apps/vscode/src/shared/ExtensionMessage.ts>
- Copilot CLI, Goose, Amp: <https://ccusage.com/guide/>
- Zed: <https://github.com/zed-industries/zed/blob/main/crates/agent/src/db.rs>
- Aider: <https://aider.chat/docs/more/analytics.html>
- Cursor: <https://forum.cursor.com/t/record-token-usage-in-local-agent-transcripts/175149>

Order of work: Codex CLI, then Gemini CLI, then OpenCode and Pi. These four keep exact tokens on disk.

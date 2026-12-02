# Cards

The recap is a fixed set of 13 cards. Each card is 1080 by 1920 pixels, the 9:16 story size.
Every person gets the same cards in the same order, with the same layout. Two shared recaps are thus easy to compare.

## What the music recaps do

Research date: 2026-12-01. The 2026 editions were not out yet.

| Pattern | Spotify Wrapped | Apple Music Replay | YouTube Music Recap |
| --- | --- | --- | --- |
| Big number first | Minutes listened | Total minutes, artist count, longest streak | Listening time and longest streak |
| Top-5 lists | Songs, artists, podcasts | Songs, artists, albums, genres | Songs, then albums |
| Personality card | 2021 Audio Aura, 2022 sixteen four-letter types, 2023 twelve characters, 2025 Listening Age and Clubs | Discovery, Loyalty, Comebacks (2025) | 2024 alter ego, 14 types in the main YouTube Recap (2025) |
| Final card | Each story has its own share card | A Highlight Reel video and a dashboard | A final summary graphic |
| Size | 9:16 stories | 9:16 reel and a web dashboard | 9:16, no crop in Stories |

What worked: the classic stats every year, one share button per card, and a clear "you" label.
What failed: the 2024 Spotify edition dropped top genres and the personality card, and readers called it boring. The 2025 Listening Age gave people in their 20s an age over 50, and some felt offended.

Rules that follow for this product:

1. Keep the same classic stats every year, so a person can compare years.
2. Show how each label is scored. The type card shows the numbers behind the type.
3. Make no judgment about age, identity, or skill.
4. End with one summary card that holds the main numbers.

Sources:

- <https://newsroom.spotify.com/2025-12-03/2025-wrapped-user-experience/>
- <https://engineering.atspotify.com/2023/1/whats-a-listening-personality>
- <https://techcrunch.com/2024/12/04/spotify-users-are-disappointed-by-an-underwhelming-wrapped-this-year>
- <https://support.apple.com/en-gb/109356>
- <https://techcrunch.com/2025/12/02/apple-musics-replay-2025-is-here>
- <https://9to5google.com/2025/11/24/youtube-music-2025-recap/>
- <https://developers.facebook.com/docs/instagram-platform/sharing-to-stories>

## The sequence

| No. | Card | Hero | Body |
| --- | --- | --- | --- |
| 01 | Cover | The year | Active days, sessions, replies. A strip of 12 months that shows which months hold logs. |
| 02 | Time | Minutes with an agent at work | Hours, the busiest weekday, a weekday bar chart |
| 03 | Tokens | All tokens | Output tokens as novels, a list of the four token kinds |
| 04 | Spend | Estimated spend | Spend per month, the price date |
| 05 | Active days | Days with AI | A calendar of 12 months, longest streak, busiest day |
| 06 | Peak hour | The busiest hour | Night share, a bar chart of 24 hours |
| 07 | Top model | The model with the most replies | Top 5 models by share of replies, as five rows that fill the lower half |
| 08 | Projects | Number of projects | Top 5 projects, names hidden by default |
| 09 | Shipped | Your commits in the repos where AI worked | A diff stat of the added and removed lines, chips for the best month, the best day, and the AI co-authors, and commits per week with the AI weeks bright |
| 10 | Top tool | The tool with the most calls | Top 5 tools by share of calls, as five rows that fill the lower half |
| 11 | Top language | The language with the most edits | Top 5 languages by share of file edits |
| 12 | AI type | The type name | Five trait meters with the line for each type |
| 13 | Summary | The type name | Ten numbers in a fixed grid |

An empty value shows a dash. A card never moves or drops out. Without commits, the Shipped card keeps its chips and its chart, with a dash for each missing value. When some replies use a model without a price, the spend card says how many.

## Metrics

| Metric | Definition |
| --- | --- |
| Reply | One unique API reply, after the dedupe in [the data sources](data-sources.md#dedupe) |
| Minutes with AI | Sort all reply times of the year. Add each gap between two replies that is 10 minutes or less. Parallel agents count one time. |
| Tokens | Fresh input, cache writes, cache reads, and output |
| Novels | Output tokens divided by 120,000, which is about 90,000 words |
| Estimated spend | See [Cost](data-sources.md#cost) |
| Active day | A local date with one reply or more |
| Longest streak | The most active days in a row |
| Peak hour | The local hour with the most replies |
| Night share | Replies from 22:00 to 04:59, divided by all replies |
| Project | The last part of `cwd`, with `.claude/worktrees/...` removed |
| Language | The file extension of each `Edit`, `MultiEdit`, `Write`, and `NotebookEdit` call. An extension without a known language counts as "Other". |
| Tool | Each `tool_use` name. All MCP tools count as one group, "MCP tools". |
| Commit | A non-merge commit of the year in a repo where AI worked, with an author email from the `user.email` settings of those repos. One commit counts one time, also when it is on many branches. |
| AI-day share | Commits on days with an AI reply, divided by the commits made between the first and the last day of the AI logs |
| AI co-author | A commit with a `Co-authored-by` trailer that names Claude, Anthropic, Copilot, Cursor, Codex, OpenAI, Gemini, Devin, or Aider |

## AI type

Each type has one trait and one line. The score of a type is its trait divided by its line. The type with the highest score wins, if that score is 1 or more. Otherwise the type is The Steady Hand.

| Type | Trait | Line |
| --- | --- | --- |
| The Conductor | Share of replies from subagents | 50% |
| The Night Shift | Night share | 35% |
| The Weekend Builder | Share of replies on Saturday and Sunday | 35% |
| The Long Haul | Median active minutes of a main session | 90 minutes |
| The Scout | Read, Grep, Glob, WebFetch, and WebSearch calls for each edit call | 5 |
| The Steady Hand | No trait over its line | |

The type card draws each trait on a meter. The white tick is the line, at the middle of the meter.

## Look

Version 2 of the cards takes the craft of the yearly music recaps, but not their brand, colors, or layout.

What we take:

- One sentence tells the story of each card. The key values are white and bold. The rest of the sentence has the tint of the card.
- A small icon tile sits inside the sentence, next to the key value.
- Each card has its own color world: a deep background, a light tint, and one accent.
- The lower half of each card holds one large visual that fades into the background.
- The last card is a summary with ten values in a fixed grid.

What is our own:

- The visuals come from the person's own data, not from photos or cover art: a ring of 365 days, a weekday chart, a wall of book spines, a month chart, a calendar, a 24-hour dial, ranked bars, a treemap, a type stack, and a radar of the five traits.
- The header shows "AI Recap" with the year in the accent color, and the card number, such as `03 / 13`.
- A fine film grain and a soft glow of the accent color sit under the visual.
- System fonts only. The cards load no font, script, or image from the network.

| Card | Background | Accent |
| --- | --- | --- |
| Cover | `#15130f` | `#ffbe5c` |
| Time | `#0e3536` | `#6fe0d2` |
| Tokens | `#1b1c47` | `#a3abff` |
| Spend | `#3a1810` | `#ff9b6e` |
| Active days | `#1e2a10` | `#c8e86e` |
| Peak hour | `#0f1433` | `#ffd36b` |
| Top model | `#2b1334` | `#e6a0ff` |
| Projects | `#1c2832` | `#90d0ff` |
| Top tool | `#31190a` | `#ffb56d` |
| Top language | `#0b2b3c` | `#78d6ff` |
| AI type | One color for each type | |
| Summary | `#111214` | `#ffbe5c` |

The diff stat on the Shipped card takes its colors from GitHub: `+N` in `#3fb950`, `−N` in `#f85149`, and five squares split by the ratio, on a `#0d1117` chip with a `#30363d` border. The signs stay, so color is never the only label. The squares show at least one square of each color when both counts are above zero.

Charts follow one rule set:

- A bar chart or a dial uses emphasis: the peak is in the accent color, the rest in the tint at low opacity.
- A ranked list uses one bar per row on one baseline. The top row is in the accent color.
- The calendar uses one accent ramp in four steps. An empty day has a faint fill. A day before the first log has only an outline.
- No chart has a second axis. Each chart has text labels, so color is never the only label.

## Layout rules

`tests/test_layout.py` opens the cards of each demo size in headless Chrome and checks these rules on every card:

1. No element reaches outside the card.
2. No text is under 32 px on the 1080 px card, which is about 10 pt on a phone.
3. The middle of each inline icon tile is within 2 px of the middle of the capital letters of its line. The tile has a size in the `cap` unit, and `vertical-align` puts its middle on the middle of the capitals.
4. The text block and the opaque part of the visual keep at least 24 px apart.

An icon and its value share one span that does not wrap, so an icon never ends a line. The text of each card is balanced over its lines.

## The page

`index.html` is one file with its CSS and JavaScript inline. It reads its data from two script files next to it, so it works from a `file://` address without a server. [Decision 0004](decisions/0004-story-page-without-a-server.md) gives the reasons.

| View | Holds |
| --- | --- |
| Loading | A card in the same frame as the story cards. The ring of the cover card is the progress: it fills with rays as the command reads the logs. One sentence in the voice of the cards gives the stage and a live count. The colors travel through the color worlds of the cards. It shows for at least 1.5 seconds, then the ring becomes the ring of the cover card. |
| Story | One card at a time, scaled to the window, on a backdrop in the color of the card. A row of 13 segments shows the position. The story moves on after 6 seconds. |
| All cards | A grid of the 13 cards, each with a link that opens its PNG file. One "Save video" button, "Play again", a link to `recap.json`, and one line about privacy. |
| Film | The address `index.html#film` shows the frame of a given time, with no controls. The command uses it to render `recap.mp4`. Each card gets 4 seconds, with a fade of 0.42 seconds between two cards. |
| Error | A card in the same frame, with the message as its sentence and the fix under it |

| Input | Action |
| --- | --- |
| Right arrow, tap on the right half | Next card |
| Left arrow, tap on the left half | Previous card |
| Space, or press and hold | Pause and continue |
| G | All cards |
| Escape | Back to the story |
| `#5` in the address | Start at card 5 |

Each control is also a button with a label, for the keyboard and for a screen reader.

Motion:

- A card enters in order: the label, the sentence line by line, the numbers count up from zero, then the visual draws. Bars grow from the baseline, rays extend, calendar cells appear in date order, ranked bars grow from the left, and the radar shape grows from the center.
- Between cards, the old card fades and moves 2% back, the new card fades in, and the backdrop color blends, in about 500 ms.
- Only `opacity` and `transform` change. The loading card is the one exception: it also blends its colors. The page uses no library.
- The motion rules sit in `airecap/web/page.css` under a `play` class. A card without the class shows its final state, and the PNG step never sets it.
- With `prefers-reduced-motion`, cards change with a short fade, the numbers show their final value, and the story does not move on alone.

## Privacy

- Everything runs on the machine. The PNG step starts a local headless Chrome with all host names mapped to nothing.
- A card never shows prompt text, file contents, file paths, or secrets.
- Project names are hidden by default as "Project 1" to "Project 5". `--show-projects` shows the folder names.
- MCP tool names are grouped, because a server name can show a private service.
- An unknown model ID shows as "Other model", and an unknown file extension as "Other", because either can hold a private name.
- `recap.json`, `recap-data.js`, `progress.js`, and the page follow the same rules as the cards. An error on the page names no path.
- The git step reads only local repositories, with `git log`. It keeps counts and dates. It never keeps a repo name, an email, a file path, or a commit message. `--no-git` skips it.

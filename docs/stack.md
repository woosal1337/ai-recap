# Stack

Checked on 2026-12-02.

| Part | Choice | Version | Why |
| --- | --- | --- | --- |
| Runtime | Python, standard library only | 3.12 or later | No install step and no third-party code, so a person can read all the code that touches their logs. |
| Cards | HTML and CSS written by `airecap/cards.py` | | The same markup gives the page and the PNG cards. |
| Page | Plain JavaScript and CSS in `airecap/web/`, inlined into `index.html` | | No build step and no library. [Decision 0005](decisions/0005-plain-javascript-and-css-with-biome.md) gives the reasons. |
| Package | `pyproject.toml` with the Hatchling build backend | Hatchling 1.28.0 | `uv tool install .` or `pipx install .` gives the `airecap` command. Hatchling runs only at build time. |
| PNG | A local Chrome or Chromium in headless mode | Any current version | `--screenshot` renders one card at 1080 by 1920. It needs no Python package. |
| Video | The same Chrome, controlled over a pipe, and ffmpeg with libx264 | Any current version | Frame-exact pictures of the story, encoded to H.264. Both tools are optional. [Decision 0007](decisions/0007-video-from-the-command.md) gives the reasons. |
| Format and lint | Ruff | 0.17.4 | The foundation default for Python |
| Types | mypy | 2.4.1 | The foundation default for Python |
| Unused code | vulture | 2.16 | The foundation default for Python |
| Page format and lint | Biome | 2.6.9 | One tool formats and lints the JavaScript and the CSS. The rule `style/noDescendingSpecificity` is off: the page styles the cards and its own views with scoped selectors, and the rule flags unrelated selectors that end in the same element. |
| Tests | `unittest` | standard library | No dependency |

## Chrome

`airecap/png.py` looks for a browser in this order:

1. The `--chrome PATH` option.
2. `google-chrome`, `chromium`, `chrome`, `microsoft-edge`, or `brave-browser` on `PATH`.
3. Chrome, Chromium, Edge, or Brave in `/Applications` on macOS.
4. A Chromium build in the Playwright cache, `~/Library/Caches/ms-playwright` or `~/.cache/ms-playwright`.

Without a browser, the command writes the HTML page and `recap.json`, and it says how to get the PNG cards.

Each screenshot uses a new temporary profile and these flags: `--headless=new`, `--disable-background-networking`, `--disable-component-update`, `--disable-sync`, `--disable-extensions`, and `--host-resolver-rules=MAP * ~NOTFOUND`.

## Layout

| Path | Holds |
| --- | --- |
| `airecap/claude_code.py` | The Claude Code reader: parse, dedupe, merge |
| `airecap/prices.py` | The dated price table and the cost formula |
| `airecap/recap.py` | The yearly numbers, the top-5 lists, and the AI type |
| `airecap/git.py` | The local git reader |
| `airecap/demo.py` | The demo recap from a fixed seed |
| `airecap/cards.py` and `airecap/cards.css` | The 13 cards |
| `airecap/page.py` and `airecap/web/` | The story page and its data file |
| `airecap/progress.py` | `progress.js` and the progress line in the terminal |
| `airecap/png.py` | The Chrome lookup and the screenshots |
| `airecap/film.py` | The video: the pipe to Chrome, the frames, and the ffmpeg call |
| `airecap/__main__.py` | The command line |
| `skill/` | The Claude Code skill. `skill/airecap` links to the package. |
| `tests/` | The unit tests, and the layout test with its script `tests/layout.js` |
| `biome.json` | The Biome settings for the page JavaScript and CSS |
| `pyproject.toml` | The package metadata and the `airecap` command |

## Sources

- Python `datetime.fromisoformat`: <https://docs.python.org/3/library/datetime.html#datetime.datetime.fromisoformat>
- Chrome headless mode: <https://developer.chrome.com/docs/chromium/headless>
- Claude Code skills: <https://code.claude.com/docs/en/skills>
- Biome: <https://biomejs.dev/reference/configuration/>
- Hatchling: <https://hatch.pypa.io/latest/config/build/>
- CSS `cap` unit: <https://developer.mozilla.org/en-US/docs/Web/CSS/length#cap>

---
name: ai-recap
description: Make a local year-in-review of the person's Claude Code use from the logs in ~/.claude, and from the local git history of the repos where AI worked, as one HTML page and thirteen 9:16 PNG share cards. Use it when the person asks to "make my AI recap", wants their year with AI, or asks for yearly AI usage stats, spend, or tokens as share cards. Runs on this machine only.
---

# AI recap

Make the recap with one command. The command reads the local Claude Code logs and the local git history. It makes no network call.

## Steps

1. Use the current year, unless the person names a year.
2. Run this command from any folder. Replace `SKILL_DIR` with the base directory of this skill, and `YEAR` with the year.

   ```bash
   PYTHONPATH="SKILL_DIR" python3 -B -m airecap --year YEAR --out "$HOME/ai-recap-YEAR"
   ```

3. Give the command a timeout of 10 minutes. A large log folder takes 1 to 3 minutes. The command opens the page in the browser at the start, so the person sees the progress and then the story. Do not pass `--no-open` here.
4. Add `--show-projects` only when the person asks for project names on the cards.
5. Read `recap.json` in the output folder. Do not read the log files yourself.
6. Tell the person the path of `index.html`, of the `cards` folder, and of `recap.mp4`. Give the minutes, the tokens, the estimated spend, the active days, and the AI type from `recap.json`.
7. If the person asks to see the cards first, run the same command with `--demo`. It reads no log.
8. Give the person a short caption for `13-summary.png`, with the minutes, the tokens, the commits, and the AI type. End it with `Make yours at github.com/woosal1337/ai-recap`.

## Rules

- Do not upload, publish, or send the cards or `recap.json`. The person shares them.
- Do not quote prompt text, file contents, or project names from the logs.
- Call the spend an estimate at public API list prices. A subscription bills differently.
- If the command says that it found no ffmpeg, say that the video needs ffmpeg. Ask before you install it.
- If the command says that it found no Chrome, tell the person to give a Chrome or Chromium binary with `--chrome PATH`. The page works without it.
- If the command says that it found no replies, say that Claude Code can remove old transcripts. The `cleanupPeriodDays` setting in `~/.claude/settings.json` sets how many days Claude Code keeps them.

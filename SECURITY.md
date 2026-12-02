# Security policy

## Report a vulnerability

Do not open a public issue for a security problem.

1. Open the repository on GitHub.
2. Go to Security, then "Report a vulnerability".
3. Describe the problem, the affected version, and the steps to reproduce it.

You get an answer within 7 days. A fix and an advisory follow as soon as possible.

## Supported versions

Only the latest release gets security fixes.

## Security model

ai-recap reads private files on your machine: the Claude Code logs, and the git history of the repos where Claude Code worked. It protects two things.

1. **Nothing leaves the machine.** The command makes no network call. The page loads no font, script, or image from the network. The steps that make the PNG cards and the video start a local headless browser with all host names blocked. The video step controls the browser over a pipe, and opens no port.
2. **No private text reaches the output.** The page, `recap.json`, `recap-data.js`, and the cards hold counts, dates, model names, tool names, and language names. They hold no prompt text, reply text, file content, file path, commit message, or email address. Project folder names stay hidden unless you pass `--show-projects`.

In scope:

- A network request from the command, the page, or the PNG step.
- Private text from the logs or from git in any output file.
- A crafted log line or a crafted repository that makes the command run code or write outside the output folder.
- Markup from a log value that runs as a script on the page.

Not in scope:

- What you do with the cards after you share them.
- A person or a program that already has access to your user account.
- The contents of your logs. Claude Code writes them, not this project.

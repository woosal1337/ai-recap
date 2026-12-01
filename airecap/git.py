import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

AI_COAUTHORS = (
    "claude",
    "anthropic",
    "copilot",
    "cursor",
    "codex",
    "openai",
    "gemini",
    "devin",
    "aider",
)
FORMAT = (
    "--format=%x00%H%x09%at%x09%(trailers:key=Co-authored-by,valueonly,separator=%x20)"
)


@dataclass
class Commit:
    sha: str
    time: datetime
    repo: str
    added: int
    removed: int
    ai_coauthor: bool


def run(folder: str | Path, *args: str) -> str | None:
    try:
        done = subprocess.run(
            ["git", "-C", str(folder), *args],
            capture_output=True,
            text=True,
            errors="replace",
            timeout=120,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout if done.returncode == 0 else None


def repositories(folders: set[str]) -> list[Path]:
    found: dict[str, Path] = {}
    for folder in sorted(folders):
        if not folder or not Path(folder).is_dir():
            continue
        answer = run(
            folder,
            "rev-parse",
            "--path-format=absolute",
            "--git-common-dir",
            "--show-toplevel",
        )
        lines = (answer or "").splitlines()
        if len(lines) == 2:
            found.setdefault(lines[0], Path(lines[1]))
    return list(found.values())


def parse(output: str, repo: str) -> list[Commit]:
    commits = []
    for record in output.split("\0")[1:]:
        lines = record.strip("\n").split("\n")
        head = lines[0].split("\t")
        if len(head) < 2 or not head[1].isdigit():
            continue
        added = removed = 0
        for line in lines[1:]:
            parts = line.split("\t")
            if len(parts) != 3 or not parts[0].isdigit() or not parts[1].isdigit():
                continue
            added += int(parts[0])
            removed += int(parts[1])
        trailers = head[2].lower() if len(head) > 2 else ""
        commits.append(
            Commit(
                sha=head[0],
                time=datetime.fromtimestamp(int(head[1]), UTC),
                repo=repo,
                added=added,
                removed=removed,
                ai_coauthor=any(name in trailers for name in AI_COAUTHORS),
            )
        )
    return commits


def read(
    folders: set[str], year: int, report: Callable[[int, int, int], None] | None = None
) -> list[Commit]:
    repos = repositories(folders)
    authors = sorted(
        {
            email
            for repo in repos
            for email in (run(repo, "config", "--get-all", "user.email") or "").split()
        }
    )
    if not authors:
        return []
    commits: dict[str, Commit] = {}
    for done, repo in enumerate(repos, start=1):
        output = run(
            repo,
            "log",
            "--all",
            "--no-merges",
            "--fixed-strings",
            f"--since={year - 1}-12-31",
            f"--until={year + 1}-01-02",
            *(f"--author={author}" for author in authors),
            FORMAT,
            "--numstat",
        )
        for commit in parse(output or "", str(repo)):
            commits.setdefault(commit.sha, commit)
        if report:
            report(done, len(repos), len(commits))
    return list(commits.values())

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {
    "spec",
    "secrets",
    "format",
    "source-comments",
    "lint",
    "markdown",
    "unused",
    "test",
    "commits",
}
HOOKS = ("pre-commit", "pre-push", "commit-msg")
BRANCH = re.compile(r"[A-Za-z0-9][\w./-]*")


def load_project():
    project = json.loads((ROOT / "PROJECT.json").read_text())
    checks = project["quality"]["checks"]
    names = [check["id"] for check in checks]
    required = REQUIRED | set(project["quality"].get("required", []))
    if len(set(names)) != len(names) or not required.issubset(names):
        raise ValueError("Configure each required quality check once.")
    for check in checks:
        command(check["argv"])
    for argv in project["commands"].values():
        command(argv)
    version = project["quality"]["pre_commit_version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Set an exact pre-commit version.")
    return project


def command(argv):
    if (
        not isinstance(argv, list)
        or not argv
        or any(not isinstance(x, str) or not x for x in argv)
    ):
        raise ValueError("Use a nonempty argument array for each command.")
    return argv


def run(argv):
    return subprocess.run(command(argv), check=False, cwd=ROOT).returncode


def hooks_install(project):
    git_root = subprocess.check_output(
        ["git", "rev-parse", "--show-toplevel"], cwd=ROOT, text=True
    ).strip()
    if Path(git_root).resolve() != ROOT:
        raise ValueError("Initialize Git in this project before installing hooks.")
    version = project["quality"]["pre_commit_version"]
    argv = [
        "uvx",
        "--from",
        "pre-commit==" + version,
        "pre-commit",
        "install",
        "--install-hooks",
    ]
    argv += [part for hook in HOOKS for part in ("--hook-type", hook)]
    result = run(argv)
    if result:
        return result
    for hook in HOOKS:
        path = subprocess.check_output(
            ["git", "rev-parse", "--git-path", "hooks/" + hook], cwd=ROOT, text=True
        ).strip()
        target = Path(path) if Path(path).is_absolute() else ROOT / path
        if not target.is_file() or not os.access(target, os.X_OK):
            raise ValueError("The required Git hook is absent or cannot run: " + hook)
    return 0


def git_output(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def merge(project, branch):
    main = project.get("github", {}).get("default_branch") or "main"
    if not BRANCH.fullmatch(branch) or branch == main:
        raise ValueError("Name the task branch to merge.")
    if git_output("status", "--porcelain"):
        raise ValueError("Commit or remove the changes before a merge.")
    if git_output("branch", "--show-current") != main:
        raise ValueError("Switch to " + main + " before a merge.")
    if run(["git", "fetch", "--prune", "origin"]):
        return 1
    if run(["git", "rev-parse", "-q", "--verify", "origin/" + branch + "^{commit}"]):
        raise ValueError("origin/" + branch + " does not exist.")
    start = git_output("rev-parse", "HEAD")
    steps = [
        ["git", "merge", "--ff-only", "origin/" + main],
        ["git", "merge", "--ff-only", "origin/" + branch],
        [sys.executable, str(ROOT / "tools" / "check-commits.py")],
        ["git", "push", "origin", main],
    ]
    for argv in steps:
        if run(argv):
            run(["git", "reset", "-q", "--keep", start])
            print(
                "Merge stopped. " + main + " is back at " + start[:12] + ".",
                file=sys.stderr,
            )
            return 1
    return 0


def main():
    project = load_project()
    arguments = sys.argv[1:]
    if len(arguments) == 2 and arguments[0] == "merge":
        return merge(project, arguments[1])
    action = arguments[0] if len(arguments) == 1 else ""
    if action == "hooks-install":
        return hooks_install(project)
    if action == "check":
        for check in project["quality"]["checks"]:
            print("Check: " + check["id"], flush=True)
            result = run(check["argv"])
            if result:
                return result
        return 0
    if action in project["commands"]:
        return run(project["commands"][action])
    raise ValueError(
        "Choose check, hooks-install, merge BRANCH, or a command from PROJECT.json."
    )


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (
        ValueError,
        KeyError,
        OSError,
        json.JSONDecodeError,
        subprocess.CalledProcessError,
    ) as error:
        print("Project check failed: " + str(error), file=sys.stderr)
        sys.exit(1)

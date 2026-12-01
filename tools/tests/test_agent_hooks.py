import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

for inherited in [
    name
    for name in os.environ
    if name.startswith(("GIT_", "PRE_COMMIT", "GITHUB_", "COMMITS_"))
]:
    os.environ.pop(inherited)

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
SPEC = importlib.util.spec_from_file_location("agent_hooks", TOOLS / "agent_hooks.py")
hooks = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(hooks)

QUALITY = importlib.util.spec_from_file_location("quality", TOOLS / "quality.py")
quality = importlib.util.module_from_spec(QUALITY)
QUALITY.loader.exec_module(quality)
REQUIRED = quality.REQUIRED

VAULT = "~/Library/CloudStorage/ProtonDrive-x/Obsidian/base"


def bash(command, cwd="/"):
    return hooks.guard(
        {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(cwd)}
    )


def tool(name, path):
    return hooks.guard(
        {"tool_name": name, "tool_input": {"file_path": path, "path": path}, "cwd": "/"}
    )


def run_git(cwd, *args):
    subprocess.run(
        [
            "git",
            "-c",
            "user.email=test@example.com",
            "-c",
            "user.name=Test",
            "-C",
            str(cwd),
            *args,
        ],
        check=True,
        capture_output=True,
    )


class TempRepo(unittest.TestCase):
    commit = True

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.repo = Path(self.folder.name)
        run_git(self.repo, "init", "-q", "-b", "main")
        if self.commit:
            (self.repo / "a.txt").write_text("a\n")
            run_git(self.repo, "add", "a.txt")
            run_git(self.repo, "commit", "-q", "-m", "Start")

    def tearDown(self):
        self.folder.cleanup()

    def switch(self, name):
        run_git(self.repo, "switch", "-q", "-c", name)

    def publish(self, name):
        run_git(self.repo, "update-ref", "refs/remotes/origin/" + name, "HEAD")


class CommitRules(TempRepo):
    def test_hook_bypass_is_blocked(self):
        self.switch("fix-x")
        for command in (
            "git commit --no-verify -m x",
            "git commit -nm x",
            "git -C . commit -an -m x",
        ):
            self.assertEqual(bash(command, self.repo), hooks.BYPASS_MESSAGE, command)

    def test_message_text_is_not_a_flag(self):
        self.switch("fix-x")
        self.assertIsNone(bash('git commit -m "drop the -n flag"', self.repo))
        heredoc = (
            "git commit -m \"$(cat <<'EOF'\nExplain git push --force here\nEOF\n)\""
        )
        self.assertIsNone(bash(heredoc, self.repo))

    def test_commit_on_main_is_blocked(self):
        self.assertIn("Do not commit on main", bash("git commit -m x", self.repo))
        self.assertIn(
            "Do not commit on main",
            bash("cd " + str(self.repo) + " && git commit -m x"),
        )

    def test_commit_on_task_branch_is_allowed(self):
        self.switch("fix-x")
        self.assertIsNone(bash("git add -A && git commit -m x", self.repo))


class FirstCommit(TempRepo):
    commit = False

    def test_first_commit_on_main_is_allowed(self):
        self.assertIsNone(bash("git commit -m Start", self.repo))


class PushRules(TempRepo):
    def test_force_push_is_blocked(self):
        self.switch("fix-x")
        for command in (
            "git push --force",
            "git push -f origin fix-x",
            "git push origin +fix-x",
        ):
            self.assertEqual(bash(command, self.repo), hooks.FORCE_MESSAGE, command)
        self.assertIsNone(bash("git push --force-with-lease origin fix-x", self.repo))

    def test_first_push_of_main_is_allowed(self):
        self.assertIsNone(bash("git push -u origin main", self.repo))

    def test_push_to_published_main_is_blocked(self):
        self.publish("main")
        for command in (
            "git push",
            "git push origin main",
            "git push origin HEAD",
            "git push origin x:main",
        ):
            self.assertIn("Do not push to main", bash(command, self.repo), command)

    def test_push_of_task_branch_is_allowed(self):
        self.publish("main")
        self.switch("fix-x")
        self.assertIsNone(bash("git push -u origin fix-x", self.repo))
        self.assertIsNone(bash("git push", self.repo))


class VaultRules(unittest.TestCase):
    def test_changes_that_lose_notes_are_blocked(self):
        for command in (
            'rm "$VAULT/projects/a.md"',
            "mv " + VAULT + "/a.md " + VAULT + "/b.md",
            'echo x > "$VAULT/a.md"',
            "find " + VAULT + "/projects -name '*.md' -delete",
            "sed -i '' s/a/b/ \"$VAULT/a.md\"",
            "rsync -a --delete src/ " + VAULT + "/projects/",
        ):
            self.assertEqual(bash(command), hooks.VAULT_MESSAGE, command)

    def test_reads_and_appends_are_allowed(self):
        for command in (
            'cat "$VAULT/board/README.md"',
            'echo x >> "$VAULT/a.md"',
            "find \"$VAULT\" -name 'KEY-1.md' -not -path '*/.*'",
            'grep -rl foo "$VAULT/projects"',
            "ls " + VAULT + "/projects 2>/dev/null",
        ):
            self.assertIsNone(bash(command), command)

    def test_root_search_is_blocked(self):
        for command in (
            'grep -r foo "$VAULT"',
            "rg foo " + VAULT + "/",
            "rg foo " + VAULT + "/notes",
        ):
            self.assertEqual(bash(command), hooks.ROOT_MESSAGE, command)

    def test_secrets_are_blocked(self):
        self.assertEqual(bash('cat "$VAULT/notes/keys/a.md"'), hooks.SECRET_MESSAGE)
        self.assertEqual(bash("grep x secret-inventory.md"), hooks.SECRET_MESSAGE)
        self.assertEqual(
            tool("Read", VAULT + "/notes/keys/secret-inventory.md"),
            hooks.SECRET_MESSAGE,
        )
        self.assertIsNone(bash("secret run API_KEY -- curl https://example.com"))

    def test_grep_tool_needs_a_subfolder(self):
        self.assertEqual(tool("Grep", VAULT), hooks.ROOT_MESSAGE)
        self.assertIsNone(tool("Grep", VAULT + "/projects"))

    def test_existing_note_cannot_be_overwritten(self):
        with tempfile.TemporaryDirectory() as folder:
            notes = Path(folder, "Obsidian", "base")
            notes.mkdir(parents=True)
            (notes / "a.md").write_text("a\n")
            self.assertEqual(tool("Write", str(notes / "a.md")), hooks.VAULT_MESSAGE)
            self.assertIsNone(tool("Write", str(notes / "b.md")))
            self.assertIsNone(tool("Edit", str(notes / "a.md")))


class OwnerRules(unittest.TestCase):
    def test_github_merge_is_blocked(self):
        for command in (
            "gh pr merge 3 --squash",
            "gh pr merge --rebase 3",
            "gh -R o/r pr merge 3",
            "gh --repo o/r pr merge --auto",
            "gh api -X PUT repos/o/r/pulls/3/merge",
            "gh api -X PUT repos/o/r/pulls/$PR/merge",
            "gh api graphql -f query='mutation { mergePullRequest(input: {}) { clientMutationId } }'",
        ):
            self.assertEqual(bash(command), hooks.MERGE_MESSAGE, command)

    def test_forged_statuses_are_blocked(self):
        for command in (
            "gh api -X POST repos/o/r/statuses/abc -f state=success -f context=checks",
            "gh api repos/o/r/check-runs --method POST --input run.json",
        ):
            self.assertEqual(bash(command), hooks.STATUS_MESSAGE, command)
        self.assertIsNone(bash("gh api repos/o/r/commits/abc/statuses"))

    def test_hook_bypass_is_blocked(self):
        for command in (
            "git -c core.hooksPath=/dev/null commit -m x",
            "git push --no-verify origin fix-x",
            "COMMITS_FROM_FORK=true git commit -m x",
        ):
            self.assertEqual(bash(command), hooks.BYPASS_MESSAGE, command)

    def test_attribution_is_blocked(self):
        heredoc = (
            "git commit -m \"$(cat <<'EOF'\nAdd x\n\n"
            'Co-Authored-By: Claude <noreply@anthropic.com>\nEOF\n)"'
        )
        for command in (
            'git commit -m "Add x" -m "Co-Authored-By: Claude <noreply@anthropic.com>"',
            heredoc,
            'gh pr create --title x --body "Done.\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)"',
            'git tag -a v1 -m "Generated with Codex"',
        ):
            self.assertEqual(bash(command), hooks.ATTRIBUTION_MESSAGE, command)

    def test_task_references_are_blocked(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        note = Path(folder.name, "body.md")
        note.write_text("It closes KEY-12.\n")
        heredoc = (
            "gh pr create --title x --body \"$(cat <<'EOF'\n"
            'Read "the plan".\n\nTask: 12\nEOF\n)"'
        )
        with mock.patch("trusted.board_key", return_value="KEY"):
            for command in (
                'git commit -m "Add x" -m "Task: 12"',
                'git commit -am "Close KEY-12"',
                heredoc,
                'gh pr edit 3 --body "Read tasks/KEY-3.md"',
                "gh pr create --head key-12-parser --title x",
                'gh release create v1 --notes "It closes KEY-12"',
                "gh release create v1 -n 'It closes KEY-12'",
                "gh api repos/o/r/issues -F body=@" + str(note),
                "gh release create v1 --notes-file " + str(note),
                "git tag key-12",
                "git push origin HEAD:key-12-parser",
                "git branch -m fix-key-12",
                "git switch -c key-12-parser",
            ):
                self.assertEqual(bash(command), hooks.TASK_MESSAGE, command)

    def test_other_identifiers_are_allowed(self):
        with mock.patch("trusted.board_key", return_value="KEY"):
            for command in (
                'git commit -m "Use SHA-256" -m "Tasks: the worker retries each one."',
                'git commit -m "Style .key-2 and x[[i-1]]"',
                "git push -u origin fix-monkey-12",
                "git log --oneline | grep KEY-12",
            ):
                self.assertIsNone(bash(command), command)

    def test_ordinary_commands_are_allowed(self):
        for command in (
            'git commit -m "Remove the co-author trailer"',
            'git commit -m x -m "Co-authored-by: Sam Lee <sam@example.com>"',
            'grep -rn "Co-authored-by:" .',
            "python3 tools/quality.py merge fix-x",
            "gh pr view 3",
            'git commit -m "Add the task list" -m "The task: one list for each user."',
            "gh api repos/o/r/commits | grep 'Co-authored-by:'",
            "git log | grep 'Signed-off-by:'; git tag -l",
            "git commit -m 'Reject Signed-off-by: trailers'",
        ):
            self.assertIsNone(bash(command), command)


class CommentRules(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        (self.root / "a.ts").write_text(
            "export const a = 1\n// old\nexport const b = 2\n"
        )
        run_git(self.root, "init", "-q")
        (self.root / ".gitignore").write_text(".env.local\n")

    def tearDown(self):
        self.folder.cleanup()

    def check(self, tool_name, data):
        return hooks.comment_problem(tool_name, data, self.root)

    def test_edit_that_creates_a_file_with_a_comment_is_blocked(self):
        edit = {"old_string": "", "new_string": "// x\nexport const c = 3\n"}
        data = {"file_path": str(self.root / "c.ts"), **edit}
        self.assertIn("// x", self.check("Edit", data))

    def test_ignored_files_are_allowed(self):
        data = {"file_path": str(self.root / ".env.local"), "content": "# local\n"}
        self.assertIsNone(self.check("Write", data))

    def test_new_file_with_a_comment_is_blocked(self):
        data = {"file_path": str(self.root / "b.ts"), "content": "const a = 1 // x\n"}
        self.assertIn("// x", self.check("Write", data))

    def test_new_file_without_comments_is_allowed(self):
        data = {"file_path": str(self.root / "b.ts"), "content": "const a = 1\n"}
        self.assertIsNone(self.check("Write", data))

    def test_edit_that_adds_a_comment_is_blocked(self):
        edit = {"old_string": "const b = 2", "new_string": "const b = 2 /* x */"}
        data = {"file_path": str(self.root / "a.ts"), **edit}
        self.assertIn("/* x */", self.check("Edit", data))

    def test_edit_near_an_existing_comment_is_allowed(self):
        edit = {"old_string": "const b = 2", "new_string": "const b = 3"}
        self.assertIsNone(
            self.check("Edit", {"file_path": str(self.root / "a.ts"), **edit})
        )

    def test_multi_edit_that_adds_a_comment_is_blocked(self):
        edits = [
            {"old_string": "const a = 1", "new_string": "const a = 0"},
            {"old_string": "const b = 2", "new_string": "const b = 2 // x"},
        ]
        data = {"file_path": str(self.root / "a.ts"), "edits": edits}
        self.assertIn("// x", self.check("MultiEdit", data))

    def test_documents_and_outside_files_are_allowed(self):
        heading = {"file_path": str(self.root / "a.md"), "content": "# Title\n"}
        self.assertIsNone(self.check("Write", heading))
        outside = {"file_path": "/tmp/elsewhere/a.ts", "content": "// x\n"}
        self.assertIsNone(self.check("Write", outside))

    def test_extensionless_script_is_read_by_its_interpreter(self):
        content = "#!/bin/sh\necho hi # note\n"
        data = {"file_path": str(self.root / "bin" / "tool"), "content": content}
        self.assertIn("# note", self.check("Write", data))
        data = {
            "file_path": str(self.root / "bin" / "tool"),
            "content": "#!/bin/sh\necho hi\n",
        }
        self.assertIsNone(self.check("Write", data))

    def test_unreadable_rules_do_not_open_the_guard(self):
        run_git(self.root, "remote", "add", "origin", "https://example.com/a/b.git")
        data = {"file_path": str(self.root / "b.ts"), "content": "// x\n"}
        self.assertIn("// x", self.check("Write", data))

    def test_relative_path_resolves_inside_the_project(self):
        data = {"file_path": "b.ts", "content": "// x\n"}
        self.assertIn("// x", self.check("Write", data))

    def test_project_guard_checks_comments(self):
        data = {
            "file_path": str(hooks.PROJECT / "tools" / "probe.ts"),
            "content": "// x\n",
        }
        payload = {"tool_name": "Write", "tool_input": data, "cwd": str(hooks.PROJECT)}
        self.assertIn(hooks.COMMENT_MESSAGE, hooks.guard(payload))


class StopCheck(TempRepo):
    def setUp(self):
        super().setUp()
        (self.repo / "tools").mkdir()
        shutil.copy(TOOLS / "quality.py", self.repo / "tools" / "quality.py")
        probe = [
            sys.executable,
            "-c",
            "import pathlib, sys; sys.exit(pathlib.Path('fail').exists())",
        ]
        checks = [{"id": name, "argv": probe} for name in sorted(REQUIRED)]
        project = {
            "commands": {},
            "quality": {
                "pre_commit_version": "4.6.2",
                "required": [],
                "checks": checks,
            },
        }
        (self.repo / "PROJECT.json").write_text(json.dumps(project))
        run_git(self.repo, "add", "-A")
        run_git(self.repo, "commit", "-q", "-m", "Add checks")

    def test_clean_tree_is_not_checked(self):
        self.assertIsNone(hooks.stop(self.repo))

    def test_passing_change_is_allowed(self):
        (self.repo / "b.txt").write_text("b\n")
        self.assertIsNone(hooks.stop(self.repo))

    def test_failing_change_blocks_once_per_state(self):
        (self.repo / "fail").write_text("x\n")
        self.assertIn(hooks.STOP_MESSAGE, hooks.stop(self.repo))
        self.assertIsNone(hooks.stop(self.repo))
        (self.repo / "fail").write_text("y\n")
        self.assertIn(hooks.STOP_MESSAGE, hooks.stop(self.repo))
        (self.repo / "fail").unlink()
        (self.repo / "b.txt").write_text("b\n")
        self.assertIsNone(hooks.stop(self.repo))


if __name__ == "__main__":
    unittest.main()

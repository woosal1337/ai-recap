import contextlib
import importlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import UTC
from pathlib import Path
from unittest import mock

import airecap
from airecap import cards, claude_code, demo, git, page, prices, recap
from airecap.__main__ import main
from airecap.progress import Progress

SECRETS = ("SECRET-PROMPT", "SECRET-ANSWER", "SECRET-FILE", "secret-project")


def assistant(
    message_id: str,
    stamp: str,
    output: int = 10,
    model: str = "claude-opus-5-5",
    tools: list[dict[str, object]] | None = None,
    agent: str = "",
) -> str:
    content: list[dict[str, object]] = [
        {"type": "text", "text": "SECRET-ANSWER"},
        *(tools or []),
    ]
    return json.dumps(
        {
            "type": "assistant",
            "timestamp": stamp,
            "sessionId": "session-1",
            "requestId": "request-" + message_id,
            "isSidechain": bool(agent),
            "agentId": agent,
            "cwd": "/work/secret-project",
            "message": {
                "id": message_id,
                "model": model,
                "content": content,
                "usage": {
                    "input_tokens": 100,
                    "output_tokens": output,
                    "cache_read_input_tokens": 1000,
                    "cache_creation_input_tokens": 300,
                    "cache_creation": {
                        "ephemeral_5m_input_tokens": 100,
                        "ephemeral_1h_input_tokens": 200,
                    },
                },
            },
        }
    )


def edit(
    tool_id: str, path: str = "/work/secret-project/SECRET-FILE.py"
) -> dict[str, object]:
    return {
        "type": "tool_use",
        "id": tool_id,
        "name": "Edit",
        "input": {"file_path": path, "new_string": "SECRET-FILE"},
    }


def user(stamp: str) -> str:
    return json.dumps(
        {
            "type": "user",
            "timestamp": stamp,
            "message": {"role": "user", "content": "SECRET-PROMPT"},
        }
    )


def htmls(data: dict[str, object]) -> dict[str, str]:
    return {card["slug"]: card["html"] for card in cards.build(data)}


def run(*argv: str) -> int:
    with (
        contextlib.redirect_stdout(io.StringIO()),
        contextlib.redirect_stderr(io.StringIO()),
    ):
        return main(["--no-open", *argv])


def write_logs(root: Path, files: dict[str, list[str]]) -> None:
    for name, lines in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")


class ParseTest(unittest.TestCase):
    def test_reads_usage_model_and_tools(self) -> None:
        reply = claude_code.parse(
            assistant("m1", "2026-03-02T10:00:00Z", tools=[edit("t1")])
        )
        assert reply is not None
        self.assertEqual(reply.model, "claude-opus-5-5")
        self.assertEqual(
            (reply.fresh, reply.write_5m, reply.write_1h, reply.read, reply.output),
            (100, 100, 200, 1000, 10),
        )
        self.assertEqual(reply.tools, {"t1": ("Edit", ".py")})

    def test_skips_other_records(self) -> None:
        self.assertIsNone(claude_code.parse(user("2026-03-02T10:00:00Z")))
        self.assertIsNone(
            claude_code.parse(
                assistant("m1", "2026-03-02T10:00:00Z", model="<synthetic>")
            )
        )
        self.assertIsNone(claude_code.parse('{"type":"assistant", broken'))

    def test_merges_split_lines_and_copied_sessions(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            write_logs(
                root,
                {
                    "a/one.jsonl": [
                        assistant("m1", "2026-03-02T10:00:00Z", output=5),
                        assistant(
                            "m1", "2026-03-02T10:00:00Z", output=80, tools=[edit("t1")]
                        ),
                    ],
                    "b/copy.jsonl": [
                        assistant(
                            "m1", "2026-03-02T10:00:00Z", output=80, tools=[edit("t1")]
                        )
                    ],
                },
            )
            replies = claude_code.read(root, 0)
        self.assertEqual(len(replies), 1)
        self.assertEqual(replies[0].output, 80)
        self.assertEqual(list(replies[0].tools), ["t1"])

    def test_tolerates_odd_fields(self) -> None:
        record = json.loads(
            assistant(
                "m1",
                "2026-03-02T10:00:00",
                tools=[{"type": "tool_use", "name": "Bash"}],
            )
        )
        record["isSidechain"] = True
        usage = record["message"]["usage"]
        usage["output_tokens"] = "abc"
        del usage["cache_creation"]
        reply = claude_code.parse(json.dumps(record))
        assert reply is not None
        self.assertEqual((reply.output, reply.write_5m, reply.write_1h), (0, 300, 0))
        self.assertEqual((reply.tools, reply.agent), ({}, "sidechain"))
        self.assertIsNotNone(reply.time.tzinfo)

    def test_skips_unreadable_files(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "gone.jsonl").symlink_to(root / "missing.jsonl")
            write_logs(root, {"a/one.jsonl": [assistant("m1", "2026-03-02T10:00:00Z")]})
            self.assertEqual(len(claude_code.read(root, 0)), 1)


class PriceTest(unittest.TestCase):
    def test_opus_cost_counts_each_token_kind(self) -> None:
        spent = prices.cost(
            "claude-opus-5-5",
            "standard",
            1_000_000,
            1_000_000,
            1_000_000,
            1_000_000,
            1_000_000,
        )
        self.assertAlmostEqual(spent or 0, 4 + 5 + 8 + 0.2 + 20)

    def test_suffixes_fast_mode_and_unknown_models(self) -> None:
        self.assertEqual(prices.model_key("claude-opus-5-5[1m]"), "claude-opus-5-5")
        self.assertEqual(
            prices.model_key("claude-haiku-4-5-20251001"), "claude-haiku-4-5"
        )
        self.assertIsNone(prices.cost("gpt-5", "standard", 1, 0, 0, 0, 1))
        self.assertIsNone(prices.model_key("claude-opus-5-9"))
        self.assertAlmostEqual(
            prices.cost("claude-opus-5-5", "fast", 0, 0, 0, 0, 1_000_000) or 0, 40
        )

    def test_haiku_long_prompt_rate(self) -> None:
        self.assertAlmostEqual(
            prices.cost("claude-haiku-5-5", "standard", 100_000, 0, 0, 0, 0) or 0, 0.01
        )
        self.assertAlmostEqual(
            prices.cost("claude-haiku-5-5", "standard", 200_000, 0, 0, 0, 0) or 0, 0.1
        )


class BuildTest(unittest.TestCase):
    def replies(self) -> list[claude_code.Reply]:
        lines = [
            assistant("m1", "2026-03-02T23:00:00Z", tools=[edit("t1")]),
            assistant("m2", "2026-03-02T23:05:00Z", tools=[edit("t1")]),
            assistant("m3", "2026-03-03T09:00:00Z", agent="agent-1"),
            assistant("m4", "2026-03-04T09:00:00Z", model="claude-sonnet-5-5"),
            assistant("m5", "2025-12-31T22:00:00Z"),
        ]
        return [reply for reply in map(claude_code.parse, lines) if reply is not None]

    def test_counts_days_hours_and_minutes(self) -> None:
        data = recap.build(self.replies(), 2026, False, UTC)
        self.assertEqual(data["replies"], 4)
        self.assertEqual(data["active_days"], 3)
        self.assertEqual(data["longest_streak"], 3)
        self.assertEqual(data["hours"][23], 2)
        self.assertEqual(data["ai_minutes"], 5)
        self.assertEqual(data["subagents"], 1)
        self.assertEqual(data["tool_calls"], 1)
        self.assertEqual(data["languages"][0]["name"], "Python")
        self.assertEqual(
            data["models"][0], {"name": "Opus 5.5", "count": 3, "share": 0.75}
        )

    def test_hides_project_names_unless_asked(self) -> None:
        self.assertEqual(
            recap.build(self.replies(), 2026, False, UTC)["projects"][0]["name"],
            "Project 1",
        )
        self.assertEqual(
            recap.build(self.replies(), 2026, True, UTC)["projects"][0]["name"],
            "secret-project",
        )

    def test_picks_the_strongest_archetype(self) -> None:
        self.assertEqual(
            recap.archetype(
                {
                    "conductor": 0.9,
                    "night": 0.4,
                    "weekend": 0,
                    "long_haul": 0,
                    "scout": 0,
                }
            )["key"],
            "conductor",
        )
        self.assertEqual(
            recap.archetype(
                {"conductor": 0, "night": 0, "weekend": 0, "long_haul": 10, "scout": 1}
            )["key"],
            "steady",
        )

    def test_makes_thirteen_cards(self) -> None:
        pages = htmls(recap.build(self.replies(), 2026, False, UTC))
        self.assertEqual(list(pages)[-1], "13-summary")
        self.assertEqual(len(pages), 13)
        self.assertIn("No commits of yours", pages["09-shipped"])
        self.assertIn(
            f"<small>Best month</small><b>{cards.DASH}</b>", pages["09-shipped"]
        )

    def test_folds_unknown_models_and_extensions(self) -> None:
        self.assertEqual(recap.model_name("claude-opus-5-5[1m]"), "Opus 5.5")
        self.assertEqual(
            recap.model_name("arn:aws:bedrock:us-east-1:000000000000:model/x"),
            "Other model",
        )
        line = assistant(
            "m1", "2026-03-02T10:00:00Z", tools=[edit("t1", "/w/a.private")]
        )
        replies = [reply for reply in [claude_code.parse(line)] if reply is not None]
        data = recap.build(replies, 2026, False, UTC)
        self.assertEqual(data["languages"][0]["name"], "Other")

    def test_spend_shows_a_dash_without_prices(self) -> None:
        line = assistant("m1", "2026-03-02T10:00:00Z", model="claude-opus-9-9")
        replies = [reply for reply in [claude_code.parse(line)] if reply is not None]
        spend = htmls(recap.build(replies, 2026, False, UTC))["04-spend"]
        self.assertIn(cards.DASH, spend)
        self.assertIn("Replies on a model without a price: 1.", spend)

    def test_shipped_card_shows_signed_lines_in_color(self) -> None:
        replies, commits = demo.make("sparse", 2026)
        pages = htmls(recap.build(replies, 2026, False, UTC, commits))
        self.assertRegex(pages["09-shipped"], r'class="add">\+[\d.]+K<')
        self.assertRegex(pages["09-shipped"], r'class="del">−[\d.]+K<')
        style = cards.STYLE.read_text()
        self.assertIn("color: #3fb950", style)
        self.assertIn("color: #f85149", style)

    def test_counts_read_as_words(self) -> None:
        replies, commits = demo.make("tiny", 2026)
        pages = htmls(recap.build(replies, 2026, False, UTC, commits))
        self.assertIn("1 day</b></span>, across <b>1 session</b>", pages["01-cover"])
        self.assertIn("under an hour", pages["02-time"])

    def test_compact_numbers(self) -> None:
        shown = [cards.compact(n) for n in (999, 100_000, 150e6, 999_950, 32.6e9)]
        self.assertEqual(shown, ["999", "100K", "150M", "1M", "32.6B"])


class GitTest(unittest.TestCase):
    def test_parses_log_records(self) -> None:
        output = (
            "\0aaa\t1772000000\tClaude <noreply@anthropic.com>\n\n10\t2\tsrc/a.py\n-\t-\tlogo.png\n3\t1\tsrc/{b.ts => c.ts}\n"
            "\0bbb\t1772003600\t\n\n1\t0\tREADME.md\n"
        )
        first, second = git.parse(output, "repo")
        self.assertEqual((first.added, first.removed, first.ai_coauthor), (13, 3, True))
        self.assertFalse(second.ai_coauthor)

    def test_reads_own_commits_and_ties_them_to_ai_days(self) -> None:
        clean = {
            key: value
            for key, value in os.environ.items()
            if not key.startswith("GIT_")
        }
        clean |= {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        with (
            mock.patch.dict(os.environ, clean, clear=True),
            tempfile.TemporaryDirectory() as folder,
        ):
            repo = Path(folder) / "secret-project"
            repo.mkdir()

            def call(*args: str, stamp: str = "") -> None:
                env = (
                    {"GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp}
                    if stamp
                    else {}
                )
                subprocess.run(
                    ["git", "-C", str(repo), *args],
                    check=True,
                    capture_output=True,
                    env={**os.environ, **env},
                )

            call("init", "-q")
            call("config", "user.email", "dev@example.com")
            call("config", "user.name", "Dev")
            (repo / "a.py").write_text("print(1)\n")
            call("add", "a.py")
            call(
                "-c",
                "commit.gpgsign=false",
                "commit",
                "-q",
                "-m",
                "one",
                stamp="2026-03-02T10:00:00+00:00",
            )
            call(
                "-c",
                "user.email=other@example.com",
                "-c",
                "commit.gpgsign=false",
                "commit",
                "-q",
                "--allow-empty",
                "-m",
                "two",
                stamp="2026-03-03T10:00:00+00:00",
            )
            commits = git.read({str(repo / "")}, 2026)
            line = assistant("m1", "2026-03-02T09:00:00Z")
            replies = [
                reply for reply in [claude_code.parse(line)] if reply is not None
            ]
            data = recap.build(replies, 2026, False, UTC, commits)
        self.assertEqual(len(commits), 1)
        self.assertEqual(data["git"]["commits"], 1)
        self.assertEqual(data["git"]["ai_day_share"], 1.0)
        self.assertNotIn("secret-project", json.dumps(data))


class DemoTest(unittest.TestCase):
    def test_each_size_needs_no_log_folder(self) -> None:
        replies = {}
        with tempfile.TemporaryDirectory() as folder:
            for size in ("full", "sparse", "tiny"):
                out = Path(folder) / size
                code = run(
                    "--demo",
                    *([] if size == "full" else [size]),
                    "--source",
                    str(Path(folder) / "missing"),
                    "--out",
                    str(out),
                    "--no-png",
                )
                self.assertEqual(code, 0)
                replies[size] = json.loads((out / "recap.json").read_text())["replies"]
        self.assertGreater(replies["full"], 1000)
        self.assertGreater(replies["sparse"], 1000)
        self.assertEqual(replies["tiny"], 3)

    def test_the_same_seed_gives_the_same_recap(self) -> None:
        self.assertEqual(demo.make("sparse", 2026), demo.make("sparse", 2026))


class ProgressTest(unittest.TestCase):
    def read(self, folder: Path) -> dict[str, object]:
        text = (folder / "progress.js").read_text()
        self.assertTrue(text.startswith("__airecapProgress(") and text.endswith(");\n"))
        return json.loads(text[len("__airecapProgress(") : -3])

    def test_writes_each_stage_and_skips_fast_repeats(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            progress = Progress(Path(folder), io.StringIO())
            progress.update("read", 0.1, replies=5)
            progress.update("read", 0.2, replies=9)
            self.assertEqual(self.read(Path(folder))["replies"], 5)
            progress.update("git", 0.75, commits=3)
            state = self.read(Path(folder))
            self.assertEqual((state["stage"], state["replies"]), ("git", 9))
            self.assertEqual(
                sorted(path.name for path in Path(folder).iterdir()), ["progress.js"]
            )

    def test_error_stage_holds_the_message_and_the_fix(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            progress = Progress(Path(folder), io.StringIO())
            progress.update("read", 0.4)
            progress.fail("It broke.", "Run it again.")
            state = self.read(Path(folder))
        self.assertEqual(
            (state["stage"], state["message"], state["fix"], state["fraction"]),
            ("error", "It broke.", "Run it again.", 0.4),
        )

    def test_keeps_the_card_count_and_the_video_state(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            progress = Progress(Path(folder), io.StringIO())
            progress.update("png", 0.9, cards=13)
            progress.update("video", 0.95, video="making")
            progress.update("done", 1.0)
            state = self.read(Path(folder))
        self.assertEqual((state["cards"], state["video"]), (13, "making"))

    def test_terminal_gets_one_line_for_each_stage(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            terminal = io.StringIO()
            progress = Progress(Path(folder), terminal)
            for fraction in (0.1, 0.5, 0.7):
                progress.update("read", fraction)
            progress.update("done", 1.0)
        self.assertEqual(terminal.getvalue(), "Reading your logs ...\nDone ...\n")


class CommandTest(unittest.TestCase):
    def test_writes_the_page_and_its_data_files(self) -> None:
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch("webbrowser.open") as browser,
        ):
            out = Path(folder)
            (out / "recap-data.js").write_text("old")
            code = run("--demo", "tiny", "--out", folder, "--no-png")
            names = {path.name for path in out.iterdir()}
            data = (out / "recap-data.js").read_text()
            state = json.loads((out / "progress.js").read_text()[18:-3])
        self.assertEqual(code, 0)
        browser.assert_not_called()
        self.assertEqual(
            names, {"index.html", "progress.js", "recap-data.js", "recap.json"}
        )
        self.assertTrue(data.startswith("__airecapData("))
        self.assertEqual(json.loads(data[14:-3])["cards"][0]["slug"], "01-cover")
        self.assertEqual(state["stage"], "done")

    def filmed(
        self, *argv: str, ffmpeg: str | None = "ffmpeg"
    ) -> tuple[set[str], dict]:
        def write(*call: object) -> None:
            Path(str(call[3])).write_bytes(b"film")

        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch("airecap.png.find_chrome", return_value="chrome"),
            mock.patch("airecap.png.render", return_value=[]),
            mock.patch("airecap.film.find_ffmpeg", return_value=ffmpeg),
            mock.patch("airecap.film.render", side_effect=write),
        ):
            code = run("--demo", "tiny", "--out", folder, *argv)
            out = Path(folder)
            names = {path.name for path in out.iterdir()}
            state = json.loads((out / "progress.js").read_text()[18:-3])
            if "recap-video.js" in names:
                state["payload"] = (out / "recap-video.js").read_text()
        self.assertEqual(code, 0)
        return names, state

    def test_writes_the_video_and_its_download_file(self) -> None:
        names, state = self.filmed()
        self.assertLessEqual({"recap.mp4", "recap-video.js"}, names)
        self.assertEqual(state["payload"], '__airecapVideo("ZmlsbQ==");\n')
        self.assertEqual((state["stage"], state["video"]), ("done", "ready"))

    def test_a_failed_video_leaves_no_file_and_no_busy_state(self) -> None:
        def fail(*call: object) -> None:
            Path(str(call[3])).write_bytes(b"half")
            call[4](1, 9)
            raise OSError("no frames")

        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch("airecap.png.find_chrome", return_value="chrome"),
            mock.patch("airecap.png.render", return_value=[]),
            mock.patch("airecap.film.find_ffmpeg", return_value="ffmpeg"),
            mock.patch("airecap.film.render", side_effect=fail),
        ):
            code = run("--demo", "tiny", "--out", folder)
            names = {path.name for path in Path(folder).iterdir()}
            state = json.loads((Path(folder) / "progress.js").read_text()[18:-3])
        self.assertEqual(code, 0)
        self.assertFalse({"recap.mp4", "recap-video.js"} & names)
        self.assertEqual((state["video"], state["message"]), ("", "The video failed."))

    def test_skips_the_video_on_request_or_without_ffmpeg(self) -> None:
        names, state = self.filmed("--no-video")
        self.assertNotIn("recap.mp4", names)
        self.assertEqual((state["video"], state["message"]), ("", ""))
        names, state = self.filmed(ffmpeg=None)
        self.assertNotIn("recap.mp4", names)
        self.assertEqual(state["message"], "No ffmpeg found, so no video.")

    def test_opens_the_page_unless_told_not_to(self) -> None:
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch("webbrowser.open", return_value=True) as browser,
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            code = main(["--demo", "tiny", "--out", folder, "--no-png"])
        self.assertEqual(code, 0)
        browser.assert_called_once()
        self.assertTrue(browser.call_args[0][0].endswith("/index.html"))

    def test_a_year_without_replies_shows_the_error_on_the_page(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "logs"
            write_logs(root, {"p/s.jsonl": [assistant("m1", "2025-03-02T10:00:00Z")]})
            out = Path(folder) / "out"
            code = run("--year", "2026", "--source", str(root), "--out", str(out))
            state = json.loads((out / "progress.js").read_text()[18:-3])
            names = {path.name for path in out.iterdir()}
        self.assertEqual(code, 1)
        self.assertEqual(state["stage"], "error")
        self.assertIn("No Claude Code replies in 2026.", state["message"])
        self.assertEqual(names, {"index.html", "progress.js"})

    def test_shell_holds_the_loading_card_and_the_error_card(self) -> None:
        shell = page.index(2026)
        self.assertNotIn("<slot", shell)
        self.assertEqual(shell.count('class="card card-cover"'), 1)
        self.assertEqual(shell.count('class="card card-stopped"'), 1)
        opening = shell.split('<div class="slide opening on"')[1].split("</section>")[0]
        self.assertEqual(opening.count("<line "), 365)
        worlds = json.loads(opening.split("data-worlds='")[1].split("'")[0])
        self.assertEqual(worlds[-1], list(cards.THEMES["cover"]))

    def test_png_cards_show_the_final_state(self) -> None:
        style = cards.STYLE.read_text()
        self.assertNotIn("animation", style)
        self.assertNotIn("transition", style)
        page_style = (cards.STYLE.parent / "web" / "page.css").read_text()
        self.assertIn(".play .label", page_style)
        replies, commits = demo.make("tiny", 2026)
        for card in cards.build(recap.build(replies, 2026, False, UTC, commits)):
            self.assertNotRegex(card["html"], r'class="[^"]*\bplay\b')


class VersionTest(unittest.TestCase):
    def test_old_python_gets_a_clear_message(self) -> None:
        with (
            mock.patch.object(sys, "version_info", (3, 9, 6)),
            self.assertRaises(SystemExit) as stopped,
        ):
            importlib.reload(airecap)
        importlib.reload(airecap)
        self.assertIn("Python 3.12 or later", str(stopped.exception))
        self.assertIn("uvx", str(stopped.exception))


class PrivacyTest(unittest.TestCase):
    def test_output_holds_no_prompt_text_file_or_project_name(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "logs"
            out = Path(folder) / "out"
            write_logs(
                root,
                {
                    "p/s.jsonl": [
                        user("2026-03-02T10:00:00Z"),
                        assistant("m1", "2026-03-02T10:01:00Z", tools=[edit("t1")]),
                    ]
                },
            )
            code = run(
                "--year", "2026", "--source", str(root), "--out", str(out), "--no-png"
            )
            self.assertEqual(code, 0)
            written = "".join(
                (out / name).read_text()
                for name in ("index.html", "recap.json", "recap-data.js", "progress.js")
            )
        for secret in (*SECRETS, folder):
            self.assertNotIn(secret, written)


if __name__ == "__main__":
    unittest.main()

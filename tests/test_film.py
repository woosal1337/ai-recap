import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from airecap import film, png
from airecap.__main__ import main

CHROME = png.find_chrome(None)
FFMPEG = film.find_ffmpeg()


@unittest.skipUnless(CHROME and FFMPEG, "The video test needs Chrome and ffmpeg.")
class FilmTest(unittest.TestCase):
    def test_renders_one_mp4_from_the_story(self) -> None:
        seen: list[tuple[int, int]] = []
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            with (
                contextlib.redirect_stdout(io.StringIO()),
                contextlib.redirect_stderr(io.StringIO()),
            ):
                main(["--demo", "tiny", "--no-open", "--no-png", "--out", folder])
            target = out / film.FILE
            film.render(
                str(CHROME),
                str(FFMPEG),
                out / "index.html",
                target,
                lambda done, total: seen.append((done, total)),
                fps=1,
            )
            head = target.read_bytes()[:12]
        self.assertEqual(head[4:8], b"ftyp")
        self.assertEqual(seen[-1][0], seen[-1][1])
        self.assertEqual(seen[-1][1], 53)


class BrowserTest(unittest.TestCase):
    def script(self, folder: str, body: str) -> str:
        path = Path(folder) / "fake-browser"
        path.write_text("#!/bin/sh\n" + body + "\n")
        path.chmod(0o755)
        return str(path)

    def test_a_silent_browser_gives_an_error_and_leaves_no_process(self) -> None:
        before = set(os.listdir("/dev/fd"))
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.object(film, "PATIENCE", 0.3),
            mock.patch.object(film, "GRACE", 0.2),
            self.assertRaises(OSError),
        ):
            film.Browser(self.script(folder, "exec sleep 30"), "about:blank")
        self.assertEqual(set(os.listdir("/dev/fd")), before)

    def test_a_broken_answer_gives_an_error(self) -> None:
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.object(film, "GRACE", 0.2),
            self.assertRaises(OSError),
        ):
            film.Browser(
                self.script(folder, "printf 'not json\\000' >&4; exec sleep 30"),
                "about:blank",
            )


if __name__ == "__main__":
    unittest.main()

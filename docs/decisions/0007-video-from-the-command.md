# 0007: The command renders the video

Date: 2026-12-02

## Context

The owner asked for one button that downloads the motion of the cards as one video file.
A page from a `file://` address cannot record itself well. A capture of the tab needs a permission prompt, runs in real time, works in Chromium only, and gives a size that depends on the window. A test also showed that a link with the `download` attribute opens the file on such a page, and does not save it.

## Decision

1. The command renders the video after the PNG cards. The page has a film mode at `index.html#film`, where a script asks for the frame of a given time. The motion is the same CSS as in the story: the film mode pauses each animation and sets its time.
2. Four headless Chrome processes write the frames as JPEG files. Each takes every fourth frame. The module `airecap/film.py` controls Chrome over a pipe with the standard library.
3. ffmpeg encodes the frames to H.264, with a correct change from the JPEG colors to BT.709. ffmpeg is an optional tool, as Chrome is.
4. The command also writes `recap-video.js`, which holds the video as text. The "Save video" button loads it, makes a file in memory, and starts a real download.

## Alternatives

| Option | Why not |
| --- | --- |
| A capture of the tab with `getDisplayMedia` | A prompt, real time, Chromium only, and no fixed size |
| An encoder in the page with WebCodecs | It needs a way to draw the page into a canvas, and a container writer by hand |
| A debugging port and a WebSocket | An open port on the machine during the render |
| GIF or animated PNG | Large files with poor color, and social networks treat them worse than video |

## Consequences

- A run takes about 30 seconds longer on a laptop. `--no-video` skips the step.
- A person without ffmpeg gets no video. The page and the command say how to get it.
- The folder holds the video two times: `recap.mp4`, and about 1.3 times its size in `recap-video.js`.
- An agent gets `recap.mp4` from the command, with no browser.

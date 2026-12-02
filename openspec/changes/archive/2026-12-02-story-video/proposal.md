## Why

The owner asked for one button that downloads the motion of the cards as one video file. A person wants to post the story as a video, and an agent must be able to hand the file over without a click in a browser.

## What Changes

- The command renders the story to `recap.mp4`: 1080 by 1920, 30 frames each second, H.264.
- The all-cards view gets one "Save video" button that downloads the file.
- `--no-video` skips the video.
- The links on the cards now say "Open the PNG", because a local page cannot start a download from a file link.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `year-recap`: adds the video and its button.

## Impact

- New module `airecap/film.py`. It controls headless Chrome over a pipe and calls ffmpeg.
- ffmpeg becomes an optional tool, like Chrome. Without it, the command writes no video and says so.
- New files in the output folder: `recap.mp4` and `recap-video.js`.
- A run takes about 30 seconds longer.

## Out of scope

- Sound.
- A landscape or square video.
- A recording in the browser.

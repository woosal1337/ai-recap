## ADDED Requirements

### Requirement: Write one video of the story

When Chrome and ffmpeg exist, the command SHALL write `recap.mp4`, one H.264 video of 1080 by 1920 pixels that plays the thirteen cards in order with their motion. The video SHALL hold the same frames on every machine for the same data. The all-cards view SHALL have one button that downloads the video. With `--no-video`, or without ffmpeg, the command SHALL write no video, and SHALL still write the page and the cards.

#### Scenario: A normal run

- **WHEN** the logs hold replies for the year, and Chrome and ffmpeg exist
- **THEN** the folder holds `recap.mp4` and `recap-video.js`, and the command prints the path of the video

#### Scenario: The save button

- **WHEN** a person opens the all-cards view after the run and clicks "Save video"
- **THEN** the browser downloads one MP4 file with the year in its name

#### Scenario: No ffmpeg

- **WHEN** ffmpeg is not on the machine
- **THEN** the command writes the page and the cards, says how to get the video, and exits with code 0

#### Scenario: The video is in work

- **WHEN** the page is open while the command renders the video
- **THEN** the button shows the progress and cannot be clicked

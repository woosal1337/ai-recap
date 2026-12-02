## 1. Film mode of the page

- [x] 1.1 Make the count of each number a function of time
- [x] 1.2 Add a film mode that shows the frame of a given time

## 2. Renderer

- [x] 2.1 Test that the renderer writes one MP4 file from the story
- [x] 2.2 Control headless Chrome over a pipe and write one JPEG for each frame
- [x] 2.3 Encode the frames with ffmpeg
- [x] 2.4 Test the command with a video, with `--no-video`, and without ffmpeg
- [x] 2.5 Add the video step, its progress, and the download file to the command

## 3. Page

- [x] 3.1 Add the "Save video" button and its states
- [x] 3.2 Name the links on the cards "Open the PNG"

## 4. Verification

- [x] 4.1 Run `python3 tools/quality.py check`
- [x] 4.2 Run the recap on real logs, play the video, and click the button in Chromium and WebKit
- [x] 4.3 Get a fresh review of the diff

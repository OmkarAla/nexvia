# Recording guide

Two narrated walkthroughs, one per project. The content is in
`AIML-01-demo-script.md` and `AIML-02-demo-script.md`; this page covers the setup so a
take is usable the first time.

## What you need

- 1920x1080 display, 30 fps
- A headset or USB microphone
- OBS Studio (recommended) or Windows Game Bar (`Win+G`) as a fallback
- A quiet room and notifications off (Focus Assist)

## OBS setup

1. **Settings -> Output**
   - Output mode: Advanced
   - Recording: encoder `x264`, rate control `CRF`, CRF 20, preset `veryfast`
   - Recording format: `mp4`
   - Recording path: a local folder, not a network drive
2. **Settings -> Video**
   - Base and output resolution: 1920x1080
   - FPS: 30
3. **Settings -> Audio**
   - Sample rate: 48 kHz
   - Desktop audio: disabled unless you want system sounds
   - Microphone: enabled
4. **Scene**
   - Source 1: Display Capture (full screen) or Window Capture (the browser)
   - Source 2: Audio Input Capture (your microphone)
   - Mic filters: Noise Suppression, then Compressor
5. **Test**
   - Record 15 seconds, speak normally, stop, play it back.
   - Check that the text is readable at 1080p and the audio is not clipping.

## Browser pre-flight

- Open the two tabs from the script (dashboard and `/audit`).
- `F11` for full screen, zoom 100%, bookmarks bar hidden (`Ctrl+Shift+B`).
- Close other apps and pause notifications.
- Refresh once immediately before recording.

## Take discipline

- Record section by section using the script timestamps.
- Start each take with 3 seconds of silence, then a hand clap; it makes trimming trivial.
- If a take is bad, stop and redo that section. Do not re-seed mid-recording.
- Name files `fraud-01-opening.mp4`, `fraud-02-case-queue.mp4`, and so on.

## Editing

- Trim silence and mistakes; keep the story, not every click.
- Add a 3-second title card with the project name and "real-data demo".
- Export 1080p MP4 (H.264, AAC).
- Target length: fraud 6-7 minutes, imaging 5-6 minutes.

## Upload

- YouTube: unlisted, title `Fraud Platform - real-time scoring demo`, description with the
  repository link and the main technologies.
- Add the link to `AIML-01/README.md` (and `AIML-02/README.md` for imaging).
- Optionally attach the MP4 to the GitHub release; do not commit raw video to git.

## Final check

- No terminals, `.env` files, tokens, browser profiles, or personal notifications.
- The education/synthetic banner is visible in every product shot.
- The numbers you say match `artifacts/demo/metrics.json` and `docs/case-study-fraud.md`.

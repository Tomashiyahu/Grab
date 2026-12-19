# Grab

An iOS Shortcut that downloads a video (or only its audio) from YouTube, Instagram, Facebook and many more sites, straight from the **Share** button. Everything runs on the iPhone with [yt-dlp](https://github.com/yt-dlp/yt-dlp) inside the free [a-Shell](https://apps.apple.com/app/id1473805438) app (the full app, not a-Shell mini — it includes ffmpeg).

`grab.py` is downloaded fresh on every run, so fixes pushed here reach the shortcut automatically. yt-dlp itself updates once a day.

## Options
- **Video - Best Quality** — highest quality that iPhone Photos can play (H.264/HEVC MP4).
- **Audio Only** — M4A audio.
- **Video - Max Resolution** — the absolute best stream, up to 4K (may be VP9/AV1; save it to Files).

## How it works
- `build.py` generates the **Grab** shortcut (sign it once on a Mac: `shortcuts sign --mode anyone --input build/Grab-unsigned.shortcut --output Grab.shortcut`).
- Share a link to Grab → pick an option → a-Shell downloads it with `grab.py` (loaded from this repo on every run).
- When the download ends, `grab.py` runs Grab again with the file path; Grab then saves it to Photos or Files, or shows the error.

Use it only for content you're allowed to save.

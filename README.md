# Grab

An iOS Shortcut that downloads videos (or just their audio) from YouTube, Instagram, Facebook and more, right from the Share sheet. Everything runs on the iPhone with [yt-dlp](https://github.com/yt-dlp/yt-dlp) inside the free [a-Shell](https://apps.apple.com/app/id1473805438) app.

**Install page:** https://tomashiyahu.github.io/Grab/

## Options
- 🎬 **Video — Best Quality**: the highest quality the Photos app can play (H.264/HEVC MP4). Saved to Photos.
- 🎵 **Audio Only**: M4A audio. Saved to Files.
- 🖥️ **Video — Max Resolution (4K)**: the absolute best stream (may be VP9/AV1). Saved to Files.

## How it's built
- `grab.py` — the downloader script that runs inside a-Shell.
- `build.py` — generates the shortcut file and embeds `grab.py` in it.
- `.github/workflows/build.yml` — on every push, builds the shortcut, signs it on a macOS runner and publishes it to GitHub Pages.

Use it only for content you're allowed to save.

# Grab

An iOS Shortcut that downloads a video (or only its audio) from YouTube, Instagram, Facebook and many more sites, straight from the **Share** button. Everything runs on the iPhone with [yt-dlp](https://github.com/yt-dlp/yt-dlp) inside the free [a-Shell](https://apps.apple.com/app/id1473805438) app (the full app, not a-Shell mini — it includes ffmpeg).

`grab.py` is downloaded fresh on every run, so fixes pushed here reach the shortcut automatically. yt-dlp itself updates once a day.

## Options
- **Video - Best Quality** — highest quality that iPhone Photos can play (H.264/HEVC MP4).
- **Audio Only** — M4A audio.
- **Video - Max Resolution** — the absolute best stream, up to 4K (may be VP9/AV1; save it to Files).

## Build the shortcut (Shortcuts app on iPhone)
1. New shortcut named **Grab**. In its details turn on **Show in Share Sheet**. In the Receive block, set *If there's no input* → **Get Clipboard**.
2. **List** with three items: `Video - Best Quality`, `Audio Only`, `Video - Max Resolution`.
3. **Choose from List** (input: List).
4. **Base64 Encode** on *Shortcut Input*, Line Breaks: **None**.
5. a-Shell **Execute Command**, Open Window: **open**, command:
   ```
   curl -fsSL https://raw.githubusercontent.com/Tomashiyahu/Grab/main/grab.py -o grab.py
   python3 grab.py "[Chosen Item]" [Base64 Encoded]
   open shortcuts://
   ```
6. **Wait to Return**.
7. a-Shell **Execute Command**, Open Window: **close**, command: `cat grab/path.txt`
8. a-Shell **Get File**, file name: *output* of step 7.
9. **Share** the file → *Save Video* or *Save to Files*.

If something fails, step 8 shows the error message.

Use it only for content you're allowed to save.

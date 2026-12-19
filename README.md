# Grab

An iOS Shortcut that downloads a video (or only its audio) from YouTube, Instagram, Facebook and many more sites, straight from the **Share** button. Everything runs on the iPhone with [yt-dlp](https://github.com/yt-dlp/yt-dlp) inside the free [a-Shell](https://apps.apple.com/app/id1473805438) app (the full app, not a-Shell mini — it includes ffmpeg).

`grab.py` is downloaded fresh on every run, so fixes pushed here reach the shortcut automatically. yt-dlp itself updates once a day.

## Options
- **Video - Best Quality** — highest quality that iPhone Photos can play (H.264/HEVC MP4).
- **Audio Only** — M4A audio.
- **Video - Max Resolution** — the absolute best stream, up to 4K (may be VP9/AV1; save it to Files).

## Build the shortcuts (Shortcuts app on iPhone)
**Grab** (shown in the Share Sheet; if there's no input → Get Clipboard)
1. **List**: `Video - Best Quality`, `Audio Only`, `Video - Max Resolution`
2. **Choose from List**
3. **Base64 Encode** *Shortcut Input* (Line Breaks: None)
4. a-Shell **Execute Command** (open the app), command:
   ```
   curl -fsSL https://raw.githubusercontent.com/Tomashiyahu/Grab/main/grab.py -o grab.py
   python3 grab.py "[Chosen Item]" [Base64 Encoded]
   ```

**Grab Save** (started by grab.py when the download ends, with the file path as text input)
1. a-Shell **Get File**, file name: *Shortcut Input* (Error if not found: on, as a copy: on)
2. **If** *Shortcut Input* contains `/photos/` → **Save to Photo Album** (File) · Otherwise → **Save File** (File) · End If

If the download fails, Grab Save shows the error message.

Use it only for content you're allowed to save.

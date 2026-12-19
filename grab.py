"""Grab -- runs inside a-Shell, launched by the "Grab" iOS Shortcut.

argv: <mode> <base64 url>   mode = best | max | audio
Writes grab/result.txt with three lines:
  OK | ERROR
  photos | files | (error message)
  relative path of the downloaded file (from the a-Shell Shortcuts folder)
"""
import base64, glob, os, re, subprocess, sys, time, traceback, importlib

BASE = os.getcwd()
OUT = os.path.join(BASE, "grab")
PKGS = "yt-dlp yt-dlp-ejs yt-dlp-apple-webkit-jsi"
STAMP = os.path.join(os.environ.get("HOME", BASE), "Documents", ".grab_last_update")
APPLE_VIDEO = ("avc", "h264", "hvc", "hev", "h265")


def result(*lines):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "result.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def fail(msg):
    result("ERROR", msg.replace("\n", " ")[:600])


def pip_update(force=False):
    try:
        last = os.path.getmtime(STAMP)
    except OSError:
        last = 0
    if not force and time.time() - last < 24 * 3600:
        return
    print("Updating downloader (once a day)...")
    subprocess.run("pip install -U -q --disable-pip-version-check " + PKGS)
    try:
        os.makedirs(os.path.dirname(STAMP), exist_ok=True)
        open(STAMP, "w").close()
    except OSError:
        pass


def progress(d):
    if d.get("status") == "downloading":
        p = (d.get("_percent_str") or "").strip()
        print("\rDownloading " + p + "     ", end="")
    elif d.get("status") == "finished":
        print("\rDownloaded. Processing...        ")


def safe_name(title):
    t = re.sub(r'[\\/:*?"<>|\n\r\t]+', " ", title or "video").strip(" .")
    t = re.sub(r"\s+", " ", t)
    return (t or "video")[:80]


def is_apple_friendly(info):
    codecs = []
    for f in info.get("requested_formats") or [info]:
        v = (f.get("vcodec") or "").lower()
        if v and v != "none":
            codecs.append(v)
    return bool(codecs) and all(c.startswith(APPLE_VIDEO) for c in codecs)


def main():
    os.makedirs(OUT, exist_ok=True)
    for old in glob.glob(os.path.join(OUT, "*")):
        if not old.endswith("grab.py"):
            try:
                os.remove(old)
            except OSError:
                pass

    if len(sys.argv) < 3:
        return fail("No link was received. Share a video link to Grab, or copy one first.")
    mode = sys.argv[1]
    try:
        url = base64.b64decode(sys.argv[2]).decode("utf-8").strip()
    except Exception:
        return fail("The shared link could not be read.")
    if not url.lower().startswith(("http://", "https://")):
        return fail("That is not a web link: " + url[:120])

    try:
        import yt_dlp  # noqa
        pip_update()
    except ImportError:
        print("First run: installing the downloader...")
        pip_update(force=True)
    importlib.invalidate_caches()
    try:
        import yt_dlp
        yt_dlp = importlib.reload(yt_dlp)
    except Exception:
        return fail("Could not install yt-dlp. Check your internet, open a-Shell and run: pip install yt-dlp")

    opts = {
        "outtmpl": os.path.join(OUT, "dl.%(ext)s"),
        "noplaylist": True,
        "playlist_items": "1",
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "progress_hooks": [progress],
        "retries": 5,
        "fragment_retries": 5,
        "socket_timeout": 30,
        "color": "never",
    }
    apple = "[vcodec~='^(avc|h264|hvc1|hev1|h265)']"
    if mode == "audio":
        opts["format"] = "bestaudio[acodec^=mp4a]/bestaudio/best"
        opts["postprocessors"] = [{"key": "FFmpegExtractAudio", "preferredcodec": "m4a"}]
    elif mode == "max":
        opts["format"] = "bv*+ba[acodec^=mp4a]/bv*+ba/b"
        opts["merge_output_format"] = "mp4"
    else:  # best quality that the Photos app can play
        opts["format"] = ("bv*" + apple + "+ba[acodec^=mp4a]/bv*" + apple + "+ba/b" + apple +
                          "/bv*+ba[acodec^=mp4a]/bv*+ba/b")
        opts["merge_output_format"] = "mp4"

    print("Grab: " + {"audio": "audio only", "max": "max resolution video"}.get(mode, "best quality video"))
    try:
        with yt_dlp.YoutubeDL(opts) as y:
            info = y.extract_info(url, download=True)
            if info.get("_type") == "playlist" and info.get("entries"):
                info = [e for e in info["entries"] if e][0]
    except Exception as e:
        msg = str(e)
        msg = re.sub(r"\x1b\[[0-9;]*m", "", msg)
        return fail("Download failed: " + msg[:400])

    files = [f for f in glob.glob(os.path.join(OUT, "dl.*"))
             if not f.endswith((".part", ".ytdl", ".json"))]
    if mode == "audio":
        files = [f for f in files if f.endswith((".m4a", ".mp3", ".aac", ".opus"))] or files
    if not files:
        return fail("The download finished but no file was created.")
    src = max(files, key=os.path.getsize)
    ext = os.path.splitext(src)[1]
    name = safe_name(info.get("title"))
    final = os.path.join(OUT, name + ext)
    os.replace(src, final)

    if mode == "audio" or mode == "max":
        kind = "files"
    else:
        kind = "photos" if (is_apple_friendly(info) and ext == ".mp4") else "files"
    result("OK", kind, os.path.relpath(final, BASE))
    print("Done! Returning to Shortcuts...")


try:
    main()
except Exception:
    fail("Unexpected error: " + traceback.format_exc()[-400:])

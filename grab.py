"""Grab -- runs inside a-Shell, launched by the "Grab" iOS Shortcut.

argv: <choice> <base64 url>
  choice = the menu item picked in the shortcut (anything containing
  "audio" -> audio only, "max" -> max resolution, otherwise best quality)
Writes grab/path.txt with ONE line:
  the downloaded file's path (relative to a-Shell's Shortcuts folder), or
  "ERROR: <message>" -- the shortcut's Get File step then shows it as an error.
"""
import base64, glob, os, re, subprocess, sys, time, traceback, importlib, urllib.parse

BASE = os.getcwd()
OUT = os.path.join(BASE, "grab")
PKGS = "yt-dlp yt-dlp-ejs yt-dlp-apple-webkit-jsi"
STAMP = os.path.join(os.environ.get("HOME", BASE), "Documents", ".grab_last_update")


def result(line):
    """Save the result and hand it back to the "Grab" shortcut (it saves the file)."""
    os.makedirs(OUT, exist_ok=True)
    line = line.replace("\n", " ").strip()
    with open(os.path.join(OUT, "path.txt"), "w", encoding="utf-8") as f:
        f.write(line)
    url = ("shortcuts://run-shortcut?name=" + urllib.parse.quote("Grab") +
           "&input=text&text=" + urllib.parse.quote(line, safe=""))
    try:
        subprocess.run("open " + url)
    except Exception:
        os.system("open '" + url + "'")


def fail(msg):
    print("\nERROR: " + msg)
    result("GRAB-ERROR: " + msg[:300])


def pip_update(force=False):
    try:
        last = os.path.getmtime(STAMP)
    except OSError:
        last = 0
    if not force and time.time() - last < 24 * 3600:
        return
    print("Updating downloader (once a day)...")
    cmd = "pip install -U -q --disable-pip-version-check " + PKGS
    try:
        subprocess.run(cmd)  # a-Shell runs a command string directly
    except Exception:
        os.system(cmd)
    try:
        os.makedirs(os.path.dirname(STAMP), exist_ok=True)
        open(STAMP, "w").close()
    except OSError:
        pass


def decode_link(raw):
    """Accept the link as Base64, URL-encoded, or plain text."""
    raw = raw.strip().strip('"').strip("'")
    if raw.lower().startswith(("http://", "https://")):
        return raw
    if "%3a" in raw.lower():
        raw = urllib.parse.unquote(raw).strip()
    try:
        txt = base64.b64decode(raw + "=" * (-len(raw) % 4)).decode("utf-8").strip()
        m = re.search(r"https?://\S+", txt)
        if m:
            return m.group(0)
    except Exception:
        pass
    found = re.search(r"https?://\S+", urllib.parse.unquote(raw))
    return found.group(0) if found else raw


def progress(d):
    if d.get("status") == "downloading":
        p = (d.get("_percent_str") or "").strip()
        print("\rDownloading " + p + "     ", end="")
    elif d.get("status") == "finished":
        print("\rDownloaded. Processing...        ")


def is_apple_friendly(info):
    codecs = [(f.get("vcodec") or "").lower() for f in (info.get("requested_formats") or [info])]
    codecs = [c for c in codecs if c and c != "none"]
    # Unknown codec (common on Facebook/Instagram) = assume H.264, which they serve.
    return all(not c.startswith(("vp", "av01", "av1")) for c in codecs)


def safe_name(title):
    t = re.sub(r'[\\/:*?"<>|\n\r\t]+', " ", title or "video").strip(" .")
    t = re.sub(r"\s+", " ", t)
    return (t or "video")[:80]


def main():
    os.makedirs(OUT, exist_ok=True)
    import shutil
    for old in glob.glob(os.path.join(OUT, "*")):
        try:
            shutil.rmtree(old) if os.path.isdir(old) else os.remove(old)
        except OSError:
            pass

    if len(sys.argv) < 3:
        return fail("No link was received. Share a video link to Grab, or copy one first.")
    choice = sys.argv[1].lower()
    mode = "audio" if "audio" in choice else ("max" if "max" in choice else "best")
    url = decode_link(" ".join(sys.argv[2:]))
    try:
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "source.txt"), "w") as f:
            f.write(url)
    except OSError:
        pass
    if not url.lower().startswith(("http://", "https://")):
        return fail("No link was received. Share a video to Grab, or copy its link first. (" + url[:80] + ")")

    try:
        import yt_dlp  # noqa
        pip_update()
    except ImportError:
        print("First run: installing the downloader...")
        pip_update(force=True)
    importlib.invalidate_caches()
    try:
        import site
        for d in [site.getusersitepackages()] + list(getattr(site, "getsitepackages", lambda: [])()):
            if d and os.path.isdir(d) and d not in sys.path:
                site.addsitedir(d)
    except Exception:
        pass
    importlib.invalidate_caches()
    try:
        import yt_dlp
    except Exception:
        return fail("The downloader was just installed. Please run Grab once more.")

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
    # Plain ASCII names: Shortcuts' Get File is unreliable with emoji/Hebrew/symbols.
    name = re.sub(r"[^A-Za-z0-9 _-]+", "", safe_name(info.get("title"))).strip()[:60] or "Grab"
    to_photos = (mode == "best" and ext == ".mp4" and is_apple_friendly(info))
    dest = os.path.join(OUT, "photos" if to_photos else "files")
    os.makedirs(dest, exist_ok=True)
    final = os.path.join(dest, ("video" if to_photos else name) + ext)
    os.replace(src, final)

    result(os.path.relpath(final, BASE))
    print("Done! Saving...")


try:
    main()
except Exception:
    fail("Unexpected error: " + traceback.format_exc()[-400:])

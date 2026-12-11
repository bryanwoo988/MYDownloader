#!/usr/bin/env python3
# MYDownloader engine
# One script for iPhone (a-Shell) and Android (Termux).
#
#   python3 mydl.py "<link or text containing a link>"   download
#   python3 mydl.py setup                                create folders + self-check
#   python3 mydl.py test                                 self-check only
#   python3 mydl.py update                               update this script (run "pip install -U -q yt-dlp yt-dlp-ejs gallery-dl" first)
#   python3 mydl.py lang zh|en                           change message language
#
# Downloads go to:
#   iPhone : <this folder>/out/    (the Shortcut saves them to Photos; the next run empties it)
#   Android: Pictures/MYDownloader and Movies/MYDownloader
# Anything Photos cannot take (audio, webm...) goes to <this folder>/files/.

import contextlib
import html
import io
import json
import logging
import os
import re
import shutil
import sys
import time
import urllib.parse
import urllib.request

VERSION = "1.6.0"
RAW_BASE = "https://raw.githubusercontent.com/bryanwoo988/MYDownloader/main"

BASE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(BASE, "work")
OUT = os.path.join(BASE, "out")
FILES = os.path.join(BASE, "files")
COOKIES = os.path.join(BASE, "cookies.txt")
LOG = os.path.join(BASE, "log.txt")
CONFIG = os.path.join(BASE, "config.json")

IS_TERMUX = "com.termux" in os.environ.get("PREFIX", "") or os.path.isdir("/data/data/com.termux")
ANDROID_PICTURES = "/sdcard/Pictures/MYDownloader"
ANDROID_MOVIES = "/sdcard/Movies/MYDownloader"

PHOTO_EXT = {"jpg", "jpeg", "png", "gif", "heic", "heif", "webp"}
VIDEO_EXT = {"mp4", "mov", "m4v"}
JUNK_EXT = {"part", "ytdl", "json", "tmp", "temp", "description", "txt", "js"}

MAX_ITEMS = 30
UA_BROWSER = ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 "
              "(KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1")
UA_PREVIEW = "facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)"

# --------------------------------------------------------------------------- messages

MSG = {
    "zh": {
        "saved": "✅ 已下载 {n} 个文件（{platform}）",
        "saved_files": "📁 另有 {n} 个文件不能放进相册，在 a-Shell 的 mydl/files 文件夹",
        "no_url": "❌ 没有找到链接。请先复制链接，或者从 App 里按“分享”。",
        "failed": "❌ 下载失败（{platform}）。",
        "hint_login": "这个内容需要登录。请按设置指南放入 cookies.txt。",
        "hint_unsupported": "不支持这个链接，请确认是帖子或视频本身的链接。",
        "hint_network": "网络有问题，请检查网络后再试。",
        "hint_private": "内容可能是私密的、已删除，或者只限某些地区。",
        "hint_youtube": "YouTube 拦截了这次下载。请先运行“更新引擎”，再试一次。",
        "hint_log": "详情请看 mydl/log.txt",
        "update_ok": "✅ 引擎已更新：yt-dlp {y}，gallery-dl {g}，脚本 {s}",
        "update_fail": "⚠️ 更新没有完全成功：{e}",
        "lang_ok": "✅ 语言已改为中文",
        "setup_ok": "✅ 设置完成！",
    },
    "en": {
        "saved": "✅ Downloaded {n} file(s) ({platform})",
        "saved_files": "📁 {n} more file(s) can't go to Photos; they are in a-Shell's mydl/files folder",
        "no_url": "❌ No link found. Copy a link first, or use Share from the app.",
        "failed": "❌ Download failed ({platform}).",
        "hint_login": "This content needs a login. Add cookies.txt as described in the guide.",
        "hint_unsupported": "This link is not supported. Use the link of the post or video itself.",
        "hint_network": "Network problem. Check your connection and try again.",
        "hint_private": "The content may be private, deleted, or region-locked.",
        "hint_youtube": "YouTube blocked this download. Run \"Update engine\" and try again.",
        "hint_log": "Details are in mydl/log.txt",
        "update_ok": "✅ Engine updated: yt-dlp {y}, gallery-dl {g}, script {s}",
        "update_fail": "⚠️ Update did not fully succeed: {e}",
        "lang_ok": "✅ Language set to English",
        "setup_ok": "✅ Setup complete!",
    },
}


def load_config():
    try:
        with open(CONFIG, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_config(cfg):
    with open(CONFIG, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)


LANG = load_config().get("lang", "zh")
if LANG not in MSG:
    LANG = "zh"


def t(key, **kw):
    return MSG[LANG][key].format(**kw)


# --------------------------------------------------------------------------- logging / progress

log = logging.getLogger("mydl")


def setup_logging():
    # Everything goes to log.txt; stdout is kept for the one-line result the Shortcut shows.
    root = logging.getLogger()
    root.handlers[:] = []
    handler = logging.FileHandler(LOG, mode="w", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(name)s %(levelname)s: %(message)s"))
    root.addHandler(handler)
    root.setLevel(logging.DEBUG)


_last_progress = [0.0]


def progress(text, percent=None):
    """Report progress to a-Shell's "Execute Long Command" so iOS keeps it running."""
    if IS_TERMUX:
        return
    now = time.time()
    if now - _last_progress[0] < 1.0:
        return
    _last_progress[0] = now
    text = re.sub(r"[^\w %./()-]", "", text)[:60]
    arg = f"{int(percent)}% {text}" if percent is not None else text
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            os.system(f"progress {arg} >/dev/null 2>&1")
    except Exception:
        pass


# --------------------------------------------------------------------------- links

URL_RE = re.compile(r"https?://[A-Za-z0-9\-._~:/?#\[\]@!$&'()*+,;=%]+")

SHORTENERS = ("pin.it", "xhslink.com", "vt.tiktok.com", "vm.tiktok.com", "lnkd.in",
              "t.co", "fb.watch", "redd.it", "share.google", "on.soundcloud.com")

PLATFORMS = [
    ("instagram", "Instagram", ("instagram.com", "instagr.am")),
    ("youtube", "YouTube", ("youtube.com", "youtu.be", "youtube-nocookie.com")),
    ("tiktok", "TikTok", ("tiktok.com",)),
    ("facebook", "Facebook", ("facebook.com", "fb.watch", "fb.com")),
    ("x", "X", ("twitter.com", "x.com", "fxtwitter.com", "vxtwitter.com")),
    ("reddit", "Reddit", ("reddit.com", "redd.it")),
    ("linkedin", "LinkedIn", ("linkedin.com", "lnkd.in")),
    ("threads", "Threads", ("threads.net", "threads.com")),
    ("xiaohongshu", "小红书", ("xiaohongshu.com", "xhslink.com")),
    ("pinterest", "Pinterest", ("pinterest.com", "pin.it")),
]


def find_url(text):
    m = URL_RE.search(text or "")
    if not m:
        return None
    return m.group(0).rstrip(".,;:!?)]'")


def host_of(url):
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def host_matches(host, domains):
    return any(host == d or host.endswith("." + d) for d in domains)


def detect_platform(url):
    host = host_of(url)
    for key, name, domains in PLATFORMS:
        if host_matches(host, domains):
            return key, name
    return "other", host or "?"


def http_open(url, ua=UA_BROWSER, timeout=25, method="GET"):
    req = urllib.request.Request(url, method=method, headers={
        "User-Agent": ua,
        "Accept-Language": "en-US,en;q=0.9,zh;q=0.8,ms;q=0.7",
    })
    return urllib.request.urlopen(req, timeout=timeout)


def resolve_short_link(url):
    host = host_of(url)
    path = urllib.parse.urlsplit(url).path
    is_reddit_share = host_matches(host, ("reddit.com",)) and "/s/" in path
    if not (host in SHORTENERS or is_reddit_share):
        return url
    try:
        with http_open(url) as r:
            final = r.geturl() or url
            body = r.read(500_000).decode("utf-8", "replace") if host_of(final) == "lnkd.in" else ""
        if body:
            # lnkd.in can show an in-between page instead of redirecting;
            # the real link is in that page.
            m = re.search(r'https?://(?:www\.)?linkedin\.com/(?:posts|feed/update|pulse)/[^"\'<>\s]+',
                          html.unescape(body))
            if m:
                final = m.group(0)
        log.info("resolved %s -> %s", url, final)
        return final
    except Exception as e:
        log.warning("could not resolve %s: %s", url, e)
        return url


def clean_url(url):
    """Drop tracking parameters that sometimes confuse extractors."""
    parts = urllib.parse.urlsplit(url)
    host = host_of(url)
    if host_matches(host, ("instagram.com", "threads.net", "threads.com", "tiktok.com", "x.com", "twitter.com")):
        return urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))
    return url


# --------------------------------------------------------------------------- files

def reset_dir(path):
    if os.path.isdir(path):
        shutil.rmtree(path, ignore_errors=True)
    os.makedirs(path, exist_ok=True)


def ensure_dirs():
    for d in (WORK, OUT, FILES):
        os.makedirs(d, exist_ok=True)


def work_files():
    found = []
    for root, _, names in os.walk(WORK):
        for n in names:
            found.append(os.path.join(root, n))
    return sorted(found)


def media_files():
    return [p for p in work_files() if ext_of(p) not in JUNK_EXT and os.path.getsize(p) > 0]


def ext_of(path):
    return os.path.splitext(path)[1].lower().lstrip(".")


def unique_dest(folder, name):
    base, ext = os.path.splitext(name)
    dest = os.path.join(folder, name)
    i = 1
    while os.path.exists(dest):
        dest = os.path.join(folder, f"{base}_{i}{ext}")
        i += 1
    return dest


def webp_to_jpg(path):
    """Photos handles JPEG everywhere; convert WebP when Pillow is available."""
    try:
        from PIL import Image
    except Exception:
        return path
    try:
        new = os.path.splitext(path)[0] + ".jpg"
        with Image.open(path) as im:
            im.convert("RGB").save(new, "JPEG", quality=95)
        os.remove(path)
        return new
    except Exception as e:
        log.warning("webp conversion failed: %s", e)
        return path


def deliver():
    """Move finished files to where the phone can see them. Returns (photos/videos, other)."""
    media, other = 0, 0
    stamp = time.strftime("%Y%m%d_%H%M%S")
    for i, path in enumerate(work_files(), 1):
        ext = ext_of(path)
        if ext in JUNK_EXT or os.path.getsize(path) == 0:
            continue
        if ext == "webp":
            path = webp_to_jpg(path)
            ext = ext_of(path)
        name = f"MYDL_{stamp}_{i:02d}.{ext}"
        if ext in PHOTO_EXT or ext in VIDEO_EXT:
            if IS_TERMUX:
                folder = ANDROID_MOVIES if ext in VIDEO_EXT else ANDROID_PICTURES
                os.makedirs(folder, exist_ok=True)
            else:
                folder = OUT
            dest = unique_dest(folder, name)
            shutil.move(path, dest)
            media += 1
            if IS_TERMUX and shutil.which("termux-media-scan"):
                os.system(f'termux-media-scan "{dest}" >/dev/null 2>&1')
        else:
            dest_folder = "/sdcard/Download/MYDownloader" if IS_TERMUX else FILES
            os.makedirs(dest_folder, exist_ok=True)
            shutil.move(path, unique_dest(dest_folder, name))
            other += 1
    shutil.rmtree(WORK, ignore_errors=True)
    return media, other


# --------------------------------------------------------------------------- engines

class EngineError(Exception):
    pass


_ffmpeg = [None]


def have_ffmpeg():
    if _ffmpeg[0] is None:
        try:
            from yt_dlp.postprocessor.ffmpeg import FFmpegPostProcessor
            with contextlib.redirect_stdout(io.StringIO()):
                _ffmpeg[0] = bool(FFmpegPostProcessor().available)
        except Exception as e:
            log.warning("ffmpeg check failed: %s", e)
            _ffmpeg[0] = False
    return _ffmpeg[0]


class _YtdlLogger:
    """Sends yt-dlp messages to log.txt, and reports each step as progress so
    iOS sees the long command is alive during the slow, non-download steps
    (page fetch, YouTube JavaScript challenge, merging)."""

    def _step(self, msg):
        m = re.match(r"\[(\w+)\][^:]*:\s*(.*)", msg or "")
        if m and not msg.startswith("[debug]"):
            progress(f"{m.group(1)} {m.group(2)}")

    def debug(self, msg):
        log.debug("yt-dlp: %s", msg)
        self._step(msg)

    def info(self, msg):
        log.info("yt-dlp: %s", msg)
        self._step(msg)

    def warning(self, msg):
        log.warning("yt-dlp: %s", msg)

    def error(self, msg):
        log.error("yt-dlp: %s", msg)


_node_patched = [False]


def patch_node_for_ashell():
    """yt-dlp sends YouTube's challenge script to node through stdin ("node -").
    In a-Shell that pipe never closes and node waits forever. Give node the
    script as a file instead, with a time limit so it can never hang."""
    if IS_TERMUX or _node_patched[0]:
        return
    _node_patched[0] = True
    try:
        import subprocess
        from yt_dlp.extractor.youtube.jsc._builtin import node as jsc_node
        from yt_dlp.extractor.youtube.jsc.provider import JsChallengeProviderError
    except Exception as e:
        log.warning("node patch not applied: %s", e)
        return

    def run_js_from_file(self, script, /):
        os.makedirs(WORK, exist_ok=True)
        path = os.path.join(WORK, "_challenge.js")
        with open(path, "w", encoding="utf-8") as f:
            f.write(script)
        cmd = [self.runtime_info.path, path]
        self.logger.debug(f"Running node from file: {' '.join(cmd)}")
        try:
            proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, text=True)
            try:
                stdout, stderr = proc.communicate(timeout=90)
            except subprocess.TimeoutExpired:
                try:
                    proc.kill()
                except Exception:
                    pass
                raise JsChallengeProviderError("node took longer than 90 seconds")
        finally:
            try:
                os.remove(path)
            except OSError:
                pass
        stderr = self._clean_stderr(stderr or "")
        if proc.returncode or stderr:
            raise JsChallengeProviderError(
                f"Error running node (returncode: {proc.returncode}): {stderr.strip()[:500]}")
        return stdout

    jsc_node.NodeJCP._run_js_runtime = run_js_from_file
    log.info("node runs challenge scripts from a file (a-Shell)")


def run_ytdlp(url, platform=None):
    import yt_dlp
    patch_node_for_ashell()

    def hook(d):
        if d.get("status") == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            if total:
                progress("Downloading", min(99, d.get("downloaded_bytes", 0) * 100 / total))

    if have_ffmpeg():
        # Prefer H.264 + AAC so every iPhone/Android gallery can play it.
        fmt = "bv*[vcodec^=avc1]+ba[acodec^=mp4a]/bv*[vcodec^=avc1]+ba/b[ext=mp4]/bv*+ba/b"
    else:
        # Without ffmpeg we cannot merge separate video/audio, so take a single file.
        fmt = "b[ext=mp4][vcodec^=avc1]/b[ext=mp4]/b"

    opts = {
        "format": fmt,
        "merge_output_format": "mp4",
        "outtmpl": {"default": os.path.join(WORK, "%(extractor_key)s_%(id).50B_%(autonumber)02d.%(ext)s")},
        "restrictfilenames": True,
        "windowsfilenames": True,
        "noplaylist": True,
        "playlistend": MAX_ITEMS,
        "overwrites": True,
        "quiet": True,
        "verbose": True,  # only goes to log.txt, via the logger
        "no_warnings": False,
        "noprogress": True,
        "logger": _YtdlLogger(),
        "progress_hooks": [hook],
        "socket_timeout": 30,
        "retries": 3,
        "fragment_retries": 3,
        # YouTube needs a JavaScript runtime; use whichever this phone has.
        "js_runtimes": {"deno": {}, "node": {}, "bun": {}, "quickjs": {}},
    }
    if os.path.isfile(COOKIES):
        opts["cookiefile"] = COOKIES
    # Instagram posts mix photos and videos. yt-dlp reads every item but only
    # downloads videos; for photos it still knows the full-size image URL.
    with_photos = platform == "instagram"
    if with_photos:
        opts["ignore_no_formats_error"] = True
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            with yt_dlp.YoutubeDL(opts) as ydl:
                if not with_photos:
                    ydl.download([url])
                    return
                info = ydl.extract_info(url, download=False)
                if info.get("_type") == "playlist":
                    entries = [e for e in (info.get("entries") or []) if e]
                else:
                    entries = [info]
                for n, entry in enumerate(entries[:MAX_ITEMS], 1):
                    progress(f"Item {n} of {len(entries)}")
                    if entry.get("requested_formats") or entry.get("url"):
                        ydl.process_info(entry)
                    else:
                        photo = best_photo_url(entry)
                        if photo:
                            _download(photo, referer="https://www.instagram.com/")
    except Exception as e:
        raise EngineError(f"yt-dlp: {e}")


def best_photo_url(entry):
    """Largest image yt-dlp lists for an item (Instagram lists the photo itself here)."""
    best, best_size = None, -1
    for t in entry.get("thumbnails") or []:
        u = t.get("url")
        if not u:
            continue
        size = (t.get("width") or 0) * (t.get("height") or 0)
        if size >= best_size:
            best, best_size = u, size
    return best or entry.get("thumbnail")


def run_gallerydl(url):
    from gallery_dl import config, job, exception

    config.clear()
    config.set(("extractor",), "base-directory", WORK)
    config.set(("extractor",), "directory", [])
    config.set(("extractor",), "skip", False)
    config.set(("extractor",), "image-range", f"1-{MAX_ITEMS}")
    config.set(("extractor", "ytdl"), "module", "yt_dlp")
    config.set(("output",), "mode", "null")
    config.set(("output",), "progress", False)
    config.set(("output",), "skip", False)
    if os.path.isfile(COOKIES):
        config.set(("extractor",), "cookies", COOKIES)

    progress("Downloading images")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            status = job.DownloadJob(url).run()
    except exception.NoExtractorError:
        raise EngineError("gallery-dl: unsupported URL")
    except Exception as e:
        raise EngineError(f"gallery-dl: {e}")
    if status and not media_files():
        raise EngineError(f"gallery-dl: exit status {status}")


def _meta_values(page, names):
    found = []
    for tag in re.findall(r"<meta\b[^>]*>", page, flags=re.I):
        key = re.search(r'(?:property|name)\s*=\s*["\']([^"\']+)["\']', tag, flags=re.I)
        val = re.search(r'content\s*=\s*["\']([^"\']+)["\']', tag, flags=re.I)
        if key and val and key.group(1).lower() in names:
            found.append(html.unescape(val.group(1)))
    return found


LI_IMAGE_RE = re.compile(r"https://media\.licdn\.com/dms/image/[^\"'\s<>\\]+")
# Pictures of people and companies on the page, not the post itself.
LI_SKIP = ("profile-displayphoto", "profile-displaybackground", "profile-framedphoto",
           "company-logo", "company-background", "school-logo", "group-logo")


def _linkedin_images(page, post_only=False):
    """Full-size images of a LinkedIn post (one per image, largest variant).

    Post photos come in sizes like feedshare-shrink_800 / _2048_1536; carousels
    and ads use other names (image-shrink_, sponsored..., document pages), so
    take any post image and group the sizes of the same picture together."""
    page = html.unescape(page).replace("\\u0026", "&").replace("\\/", "/")
    best, order = {}, []
    for u in LI_IMAGE_RE.findall(page):
        if any(k in u for k in LI_SKIP):
            continue
        # On a full page (not the embed page) only "feedshare" pictures are
        # surely the post's own; anything else may be a banner or another post.
        if post_only and "feedshare" not in u:
            continue
        m = re.search(r"/dms/image/(?:v2/)?([^/]+)/([^/]+?)(?:_(\d+))?(?:_\d+)?/", u)
        if not m:
            continue
        key = (m.group(1), re.sub(r"_\d+$", "", m.group(2)))
        size = int(m.group(3) or 0)
        if key not in best:
            order.append(key)
        if key not in best or size > best[key][0]:
            best[key] = (size, u)
    return [best[k][1] for k in order]


def _linkedin_pages(url, page=""):
    """The post page, then LinkedIn's public embed page, which shows public
    posts (including image carousels) without logging in."""
    found = []
    for kind, num in re.findall(r"(activity|ugcPost|share)[:-](\d{15,25})", url + " " + page):
        if (kind, num) not in found:
            found.append((kind, num))
    pages = []
    for kind, num in found:
        pages.append(f"https://www.linkedin.com/embed/feed/update/urn:li:{kind}:{num}")
    return pages


def _download(url, referer=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA_BROWSER, **({"Referer": referer} if referer else {})})
    with urllib.request.urlopen(req, timeout=60) as r:
        ctype = (r.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        ext = {
            "image/jpeg": "jpg", "image/png": "png", "image/webp": "webp", "image/gif": "gif",
            "image/heic": "heic", "video/mp4": "mp4", "video/quicktime": "mov",
        }.get(ctype) or ext_of(urllib.parse.urlsplit(url).path) or "bin"
        os.makedirs(WORK, exist_ok=True)
        dest = unique_dest(WORK, f"web_{len(work_files()) + 1:02d}.{ext}")
        with open(dest, "wb") as f:
            shutil.copyfileobj(r, f)


def run_webpage(url, platform):
    """Last resort: read the media links a page publishes for link previews."""
    progress("Reading page")
    page = ""
    for ua in (UA_PREVIEW, UA_BROWSER):
        try:
            with http_open(url, ua=ua) as r:
                page = r.read(3_000_000).decode("utf-8", "replace")
            if "og:" in page:
                break
        except Exception as e:
            log.warning("page fetch (%s) failed: %s", ua[:20], e)
    if not page:
        raise EngineError("webpage: could not load page")

    urls = []
    if platform == "linkedin":
        # The embed page holds only this post; the full page can also show
        # photos of other posts, so it is the second choice.
        urls, tried = [], []
        for embed in _linkedin_pages(url, page):
            if urls:
                break
            tried.append(embed)
            try:
                with http_open(embed) as r:
                    urls = _linkedin_images(r.read(3_000_000).decode("utf-8", "replace"))
            except Exception as e:
                log.warning("linkedin embed %s failed: %s", embed, e)
        if not urls:
            tried.append(url)
            urls = _linkedin_images(page, post_only=True)
        log.info("linkedin: %d image(s) from %s", len(urls), tried)
        if not urls:
            kinds = sorted(set(re.findall(r"/dms/image/(?:v2/)?[^/]+/([a-z-]+)", html.unescape(page))))
            log.info("linkedin: image kinds on page: %s; login wall: %s", kinds,
                     "authwall" in page or "login" in page[:5000].lower())
        if not urls:
            title = re.search(r"<title[^>]*>([^<]{0,150})", page)
            raise EngineError(f"linkedin: no post photos found (page: {title.group(1).strip() if title else '?'})")
    if not urls:
        urls = _meta_values(page, {"og:video:secure_url", "og:video:url", "og:video", "twitter:player:stream"})
    if not urls:
        urls = _meta_values(page, {"og:image:secure_url", "og:image", "og:image:url", "twitter:image", "twitter:image:src"})
    seen, ordered = set(), []
    for u in urls:
        # static.licdn.com etc. serve site artwork such as "Posted on LinkedIn".
        if host_of(u).startswith("static."):
            continue
        if u.startswith("http") and u not in seen:
            seen.add(u)
            ordered.append(u)
    if not ordered:
        raise EngineError("webpage: no media found")
    for u in ordered[:MAX_ITEMS]:
        try:
            _download(u, referer=url)
        except Exception as e:
            log.warning("download %s failed: %s", u, e)
    if not media_files():
        raise EngineError("webpage: downloads failed")


# Which tools to try, in order, for each platform.
#   gallery-dl first where posts mix photos and videos (it gets both);
#   yt-dlp first where posts are mostly videos.
ENGINE_ORDER = {
    "instagram": ("yt-dlp", "gallery-dl", "web"),
    "youtube": ("yt-dlp",),
    "tiktok": ("yt-dlp", "gallery-dl", "web"),
    "facebook": ("yt-dlp", "web"),
    "x": ("yt-dlp", "gallery-dl", "web"),
    "reddit": ("yt-dlp", "gallery-dl", "web"),
    "linkedin": ("yt-dlp", "web"),
    "threads": ("web",),
    "xiaohongshu": ("yt-dlp", "web"),
    "pinterest": ("gallery-dl", "yt-dlp", "web"),
    "other": ("yt-dlp", "gallery-dl", "web"),
}


def hint_for(errors, platform):
    text = " ".join(errors).lower()
    if "no post photos found" in text:
        return t("hint_private")
    if platform == "youtube" and ("sign in to confirm" in text or "bot" in text or "po token" in text or "403" in text):
        return t("hint_youtube")
    if any(k in text for k in ("login", "log in", "cookies", "sign in", "authentication", "401", "rate-limit", "rate limit")):
        return t("hint_login")
    if any(k in text for k in ("unsupported url", "no extractor", "unsupported")):
        return t("hint_unsupported")
    if any(k in text for k in ("urlopen error", "timed out", "name resolution", "network is unreachable",
                               "connection reset", "nodename nor servname", "failed to resolve")):
        return t("hint_network")
    if any(k in text for k in ("private", "not available", "404", "removed", "deleted", "geo")):
        return t("hint_private")
    return ""


def download(text):
    url = find_url(text)
    if not url:
        return False, t("no_url")
    reset_dir(WORK)
    if not IS_TERMUX:
        # The Shortcut saved last run's files to Photos already. Clearing them here
        # means the Shortcut needs no "Delete Files" step (iOS always asks before
        # deleting files in another app's folder) and nothing is saved twice.
        reset_dir(OUT)
    ensure_dirs()
    url = clean_url(resolve_short_link(url))
    key, name = detect_platform(url)
    log.info("url=%s platform=%s ffmpeg=%s", url, key, have_ffmpeg())

    runners = {
        "yt-dlp": lambda: run_ytdlp(url, key),
        "gallery-dl": lambda: run_gallerydl(url),
        "web": lambda: run_webpage(url, key),
    }
    errors = []
    for engine in ENGINE_ORDER.get(key, ENGINE_ORDER["other"]):
        log.info("trying %s", engine)
        started = time.time()
        try:
            runners[engine]()
        except EngineError as e:
            errors.append(str(e))
            log.warning("%s", e)
        except Exception as e:  # an engine bug must not stop the next engine
            errors.append(f"{engine}: {e!r}")
            log.exception("%s crashed", engine)
        log.info("%s finished in %.1fs", engine, time.time() - started)
        if media_files():
            break
        reset_dir(WORK)

    media, other = deliver()
    if media == 0 and other == 0:
        parts = [t("failed", platform=name), hint_for(errors, key), t("hint_log")]
        return False, " ".join(p for p in parts if p)
    lines = []
    if media:
        lines.append(t("saved", n=media, platform=name))
    if other:
        lines.append(t("saved_files", n=other))
    return True, "\n".join(lines)


# --------------------------------------------------------------------------- maintenance

def versions():
    try:
        import yt_dlp
        y = yt_dlp.version.__version__
    except Exception:
        y = "-"
    try:
        import gallery_dl
        g = gallery_dl.version.__version__
    except Exception:
        g = "-"
    return y, g


def js_runtime():
    for name in ("deno", "node", "bun", "qjs", "quickjs"):
        if shutil.which(name):
            return name
    return None


def self_check():
    y, g = versions()
    ff = have_ffmpeg()
    js = js_runtime()
    ok = lambda b: "✅" if b else "⚠️"
    lines = [
        f"MYDownloader {VERSION}  ({'Android/Termux' if IS_TERMUX else 'iPhone/a-Shell'})",
        f"{ok(sys.version_info >= (3, 9))} Python {sys.version.split()[0]}",
        f"{ok(y != '-')} yt-dlp {y}",
        f"{ok(g != '-')} gallery-dl {g}",
        f"{ok(ff)} ffmpeg: {'OK' if ff else ('没有 / missing  →  pkg install ffmpeg' if IS_TERMUX else '没有 / missing')}",
        f"{ok(js)} JavaScript (YouTube): {js or '没有 / not found'}",
        f"{'🍪' if os.path.isfile(COOKIES) else '  '} cookies.txt: {'有 / found' if os.path.isfile(COOKIES) else '没有 / none (optional)'}",
        f"📂 {OUT if not IS_TERMUX else ANDROID_PICTURES + ' , ' + ANDROID_MOVIES}",
    ]
    return "\n".join(lines)


def update():
    """Update this script. yt-dlp / gallery-dl are updated by the pip line that runs before it."""
    errors = []
    new_version = VERSION
    try:
        with http_open(f"{RAW_BASE}/engine/mydl.py", ua="MYDownloader-updater") as r:
            code = r.read().decode("utf-8")
        if "# MYDownloader engine" not in code:
            raise ValueError("unexpected file")
        m = re.search(r'^VERSION = "([^"]+)"', code, flags=re.M)
        new_version = m.group(1) if m else "?"
        tmp = os.path.abspath(__file__) + ".new"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(code)
        os.replace(tmp, os.path.abspath(__file__))
    except Exception as e:
        errors.append(f"script: {e}")

    y, g = versions()
    msg = t("update_ok", y=y, g=g, s=new_version)
    if errors:
        msg += "\n" + t("update_fail", e="; ".join(errors))
    return msg


def main(argv):
    os.makedirs(BASE, exist_ok=True)
    setup_logging()
    arg = " ".join(argv).strip()
    cmd = arg.lower()
    global LANG

    if cmd in ("setup", "test", "check"):
        ensure_dirs()
        cfg = load_config()
        cfg.setdefault("lang", LANG)
        save_config(cfg)
        print(self_check())
        if cmd == "setup":
            print(t("setup_ok"))
        return 0
    if cmd == "update":
        print(update())
        return 0
    if cmd.startswith("lang"):
        choice = cmd.split()[-1] if len(cmd.split()) > 1 else ""
        if choice not in MSG:
            print("python3 mydl.py lang zh   |   python3 mydl.py lang en")
            return 1
        cfg = load_config()
        cfg["lang"] = LANG = choice
        save_config(cfg)
        print(t("lang_ok"))
        return 0

    try:
        ok, message = download(arg)
    except Exception as e:
        log.exception("unexpected error")
        ok, message = False, f"{t('failed', platform='?')} {e} {t('hint_log')}"
    print(message)
    # Exit 0 even on failure so the Shortcut still shows the message.
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

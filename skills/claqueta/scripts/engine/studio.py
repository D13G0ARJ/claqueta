"""What record.py talks to: scenes, cues, cursor, frames and cuts.

The narration is in charge. Each scene lasts at least as long as its voice, and
cue() waits for the exact moment a word is spoken.
"""
import functools
import importlib.util
import math
import subprocess
import threading
import time
from contextlib import contextmanager
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .cards import card_html

DESKTOP = {"width": 1536, "height": 864}   # scaled to 1080p later: the UI reads 25% larger
PHONE = {"width": 390, "height": 844}
FOCUS_JS = (Path(__file__).parent / "focus.js").read_text(encoding="utf-8")


class Studio:
    # Frame colours. Keep one meaning per colour across the whole series.
    LOOK, RESULT, WARN, WRONG = "#2563eb", "#16a34a", "#b45309", "#dc2626"

    def __init__(self, page, project, base_url):
        self.page, self.project, self.base = page, project, base_url.rstrip("/")
        self.voice = project.load("voice.json")
        self.size = PHONE if project.mobile else DESKTOP
        self.timeline, self.cuts = [], []
        self._cut = 0.0
        self._t0 = time.perf_counter()

    # ------------------------------------------------------------------- time
    def _raw(self):
        return time.perf_counter() - self._t0

    def now(self):
        """Seconds in the FINISHED video (what was cut does not count)."""
        return self._raw() - self._cut

    def pause(self, seconds):
        if seconds > 0:
            self.page.wait_for_timeout(seconds * 1000)

    @contextmanager
    def scene(self, sid, card=False, tail=0.7):
        if sid not in self.voice:
            raise KeyError("scene %r is not in the script (or run the voice step)" % sid)
        self.current = {"id": sid, "start": round(self.now(), 3), "card": card}
        self.timeline.append(self.current)
        print("  scene  %-14s @ %5.1f s" % (sid, self.current["start"]))
        yield self
        left = self.current["start"] + self.voice[sid]["duration"] + tail - self.now()
        if left < -1.5:
            print("         ! the actions ran %.1f s past the voice" % -left)
        self.pause(left)
        self.clear()

    def cue(self, name, lead=0.15):
        """Wait until the voice reaches {name} in the current scene."""
        cues = self.voice[self.current["id"]]["cues"]
        if name not in cues:
            raise KeyError("no {%s} in scene %s" % (name, self.current["id"]))
        late = self.now() - (self.current["start"] + cues[name] - lead)
        if late > 0.8:
            print("         ! {%s} is %.1f s late" % (name, late))
        self.pause(-late)

    @contextmanager
    def skip(self):
        """Whatever happens in here (logins, slow loads) is cut from the video."""
        a = self._raw()
        yield
        b = self._raw()
        self.cuts.append([round(a, 3), round(b, 3)])
        self._cut += b - a

    # ------------------------------------------------------------- navigation
    def goto(self, path="/", wait=None):
        """Open a page; the loading time is cut."""
        with self.skip():
            self.page.goto(path if "://" in path else self.base + path, wait_until="load")
            if wait:
                self.wait(wait)
            self.pause(0.3)

    def wait(self, css=None, text=None, timeout=20):
        """Wait for something VISIBLE. Never sleep hoping the server is done."""
        self._box(self._q(css, text), scroll=False, timeout=timeout)

    def card(self, name, scene):
        s = self.project.script
        with self.skip():
            self.page.goto("about:blank")
            self.page.set_content(card_html(s["cards"][name], s.get("accent", "#facc15"),
                                            self.project.lang, self.project.mobile))
        with self.scene(scene, card=True):
            pass

    # ----------------------------------------------------------------- acting
    @staticmethod
    def _q(css=None, text=None, nth=0, up=0, within=None):
        if isinstance(within, str):
            within = {"css": within}
        q = {"css": css, "text": text, "nth": nth, "up": up, "within": within}
        return {k: v for k, v in q.items() if v}

    def _box(self, q, scroll=True, timeout=15):
        end = time.time() + timeout
        while time.time() < end:
            b = self.page.evaluate("([q, s]) => window.__focus && window.__focus.box(q, s)", [q, scroll])
            if b and b.get("scrolling"):
                self.pause(0.6)
                scroll = False
            elif b:
                return b
            else:
                self.pause(0.1)
        raise RuntimeError("not on screen: %r" % q)

    def _travel(self, x, y, seconds):
        p = self.page.evaluate("() => window.__focus ? window.__focus.position() : {x: -1, y: -1}")
        x0, y0 = p["x"], p["y"]
        if x0 < 0 or y0 < 0:
            x0, y0 = self.size["width"] / 2, self.size["height"] * .65
        start, k = time.perf_counter(), 0.0
        while k < 1:
            k = min(1.0, (time.perf_counter() - start) / seconds)
            e = 0.5 - math.cos(math.pi * k) / 2     # ease in and out
            self.page.mouse.move(x0 + (x - x0) * e, y0 + (y - y0) * e)
            self.page.wait_for_timeout(12)

    def point(self, css=None, text=None, seconds=0.6, **where):
        """Take the cursor there without clicking."""
        b = self._box(self._q(css, text, **where))
        self._travel(b["x"], b["y"], seconds)

    def click(self, css=None, text=None, seconds=0.6, after=0.5, **where):
        """Travel there and click, so people see what was pressed."""
        self.point(css, text, seconds, **where)
        self.pause(0.18)
        self.page.mouse.down()
        self.pause(0.09)
        self.page.mouse.up()
        self.pause(after)

    def type(self, value, css=None, text=None, delay=0.055, replace=False, **where):
        """Click the field and type at human speed."""
        self.click(css, text, after=0.15, **where)
        if replace:
            self.page.keyboard.press("ControlOrMeta+a")
        self.page.keyboard.type(value, delay=delay * 1000)

    def select(self, css, value):
        """Native <select>: its popup is never recorded, so open it inside the page."""
        self.page.eval_on_selector(css, "e => { e.size = Math.min(8, e.options.length) }")
        self.point(css)
        self.pause(0.5)
        self.page.select_option(css, value)
        self.pause(0.5)
        self.page.eval_on_selector(css, "e => { e.size = 0 }")

    def mark(self, css=None, text=None, label=None, number=None, color=LOOK, dim=False, pad=6, **where):
        """Frame what the voice is naming. `label` may be a key of script["labels"]."""
        q = self._q(css, text, **where)
        self._box(q)
        label = self.project.script.get("labels", {}).get(label, label)
        return self.page.evaluate("([q, o]) => window.__focus.mark(q, o)", [
            q, {"label": label, "number": number, "color": color, "dim": dim, "pad": pad}])

    def clear(self, frame=None):
        """Remove one frame, or all of them."""
        self.page.evaluate("i => window.__focus && window.__focus.clear(i)", frame)


class _Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


@contextmanager
def _site(project):
    """base_url of the app; serves a static folder if the script asks for it."""
    folder = project.script.get("serve")
    if not folder:
        yield project.script.get("base_url", "http://localhost:3000")
        return
    root = (project.folder / folder).resolve()
    srv = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Quiet, directory=str(root)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        yield "http://127.0.0.1:%d" % srv.server_port
    finally:
        srv.shutdown()


def clap(s):
    """Like on a film set: a flash that ties the tape to our clock.

    The tape starts rolling at an unknown moment, and later the busier the
    computer is. Returns when it flashed; the flash itself is cut."""
    with s.skip():
        s.page.set_content("<body style='background:#000'>")
        s.pause(0.4)
        at = s._raw()
        s.page.evaluate("() => { document.body.style.background = '#f0f' }")
        s.pause(0.4)
    return at


def clap_on_tape(raw):
    """Second of the tape where the magenta flash shows up."""
    fps = 50
    rgb = subprocess.run(["ffmpeg", "-v", "error", "-t", "20", "-i", str(raw), "-vf",
                          "fps=%d,scale=1:1" % fps, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    for i in range(0, len(rgb) - 2, 3):
        if rgb[i] > 150 and rgb[i + 1] < 90 and rgb[i + 2] > 150:
            return i / 3 / fps
    raise SystemExit("The sync flash is not on the tape. Record again.")


def record(project):
    from playwright.sync_api import sync_playwright

    spec = importlib.util.spec_from_file_location("record", project.folder / "record.py")
    take = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(take)

    phone = project.mobile
    size = PHONE if phone else DESKTOP
    with _site(project) as base, sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(
            viewport=size, record_video_dir=project.out, record_video_size=size,
            device_scale_factor=2 if phone else 1, is_mobile=phone, has_touch=phone,
            locale=project.script.get("locale", project.lang))
        if phone:
            ctx.add_init_script("window.__focusTouch = true")
        ctx.add_init_script(FOCUS_JS)
        page = ctx.new_page()
        page.on("dialog", lambda d: d.accept())
        page.on("pageerror", lambda e: print("         ! page error:", str(e)[:140]))
        s = Studio(page, project, base)
        try:
            flash = clap(s)
            take.record(s)
            s.pause(0.6)
        except Exception:
            page.screenshot(path=project.out / "failed.png")
            print("  what was on screen: %s" % (project.out / "failed.png"))
            raise
        finally:
            length = s._raw()
            video = page.video
            ctx.close()
            video.save_as(project.raw)
            video.delete()
            browser.close()

    offset = clap_on_tape(project.raw) - flash
    project.save("timeline.json", {"offset": round(offset, 3), "raw_length": round(length, 3),
                                   "length": round(length - s._cut, 3),
                                   "cuts": s.cuts, "scenes": s.timeline})

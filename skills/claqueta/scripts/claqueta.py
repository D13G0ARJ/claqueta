#!/usr/bin/env python3
"""Claqueta: narrated, reproducible videos of real web apps.

  doctor                 is everything installed?
  new     <folder>       start a video from the template
  voice   <folder>       script -> narration
  record  <folder>       drive the app and record it
  render  <folder>       final MP4, light copy and .srt
  check   <folder>       contact sheet and automatic checks
  all     <folder>       voice + record + render + check
"""
import argparse
import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "template"


def doctor():
    results = []

    def line(good, name, fix):
        results.append(bool(good))
        print("  %s %-20s %s" % ("ok" if good else "NO", name, "" if good else "-> " + fix))

    line(sys.version_info >= (3, 9), "Python 3.9+", "https://python.org")
    has_playwright = importlib.util.find_spec("playwright")
    line(has_playwright, "playwright", "pip install playwright")
    if has_playwright:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            line(Path(p.chromium.executable_path).exists(), "Chromium", "python -m playwright install chromium")
    line(importlib.util.find_spec("edge_tts"), "edge-tts", "pip install edge-tts")
    line(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg and ffprobe",
         "winget install ffmpeg | brew install ffmpeg | apt install ffmpeg")
    if shutil.which("ffmpeg"):
        filters = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
        line(" ass " in filters, "ffmpeg with libass", "install a full ffmpeg build (subtitles need it)")
    return all(results)


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    ap = argparse.ArgumentParser(prog="claqueta", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["doctor", "new", "voice", "record", "render", "check", "all"])
    ap.add_argument("folder", nargs="?")
    ap.add_argument("--lang", help="use script.<lang>.json")
    a = ap.parse_args()
    if a.step == "doctor":
        sys.exit(0 if doctor() else 1)
    if not a.folder:
        ap.error("'%s' needs the video folder" % a.step)
    if a.step == "new":
        if Path(a.folder).exists():
            sys.exit("%s already exists" % a.folder)
        shutil.copytree(TEMPLATE, a.folder)
        print("Created %s. Edit the script and record.py, then run 'all'." % a.folder)
        return

    from engine import render, studio, voice
    from engine.project import Project
    project = Project(a.folder, a.lang)
    good = True
    if a.step in ("voice", "all"):
        voice.generate(project)
    if a.step in ("record", "all"):
        studio.record(project)
    if a.step in ("render", "all"):
        render.render(project)
    if a.step in ("check", "all"):
        good = render.check(project)
    sys.exit(0 if good else 1)


if __name__ == "__main__":
    main()

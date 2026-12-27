"""Tape + voices + subtitles -> 1080p MP4, a light copy to share, and QA."""
from .project import duration, run
from .subtitles import ass, events, srt

FPS = 30


def kept(offset, cuts, end):
    """Stretches of the tape that stay, in tape seconds."""
    out, at = [], offset
    for a, b in cuts:
        if a + offset > at:
            out.append((at, a + offset))
        at = b + offset
    if offset + end > at:
        out.append((at, offset + end))
    return out


def render(project):
    tl, voice = project.load("timeline.json"), project.load("voice.json")
    evs = events(project, tl, voice)
    (project.out / "subs.ass").write_text(ass(evs), encoding="utf-8")
    project.final.with_suffix(".srt").write_text(srt(evs), encoding="utf-8")

    keep = "+".join("gte(t,%.3f)*lt(t,%.3f)" % k for k in kept(tl["offset"], tl["cuts"], tl["raw_length"]))
    video = "[0:v]fps=%d,select='%s',setpts=N/%d/TB," % (FPS, keep, FPS)
    if project.mobile:
        video += "scale=-2:1040:flags=lanczos,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x11151f"
    else:
        video += "scale=1920:1080:flags=lanczos"
    if project.script.get("subtitles", True):
        video += ",ass=subs.ass"

    cmd = ["ffmpeg", "-y", "-v", "error", "-i", project.raw]
    graph, labels = [video + "[v]"], ""
    for i, sc in enumerate(tl["scenes"], 1):
        cmd += ["-i", project.audio / (sc["id"] + ".mp3")]
        graph.append("[%d:a]aresample=48000,adelay=%d:all=1[a%d]" % (i, round(sc["start"] * 1000), i))
        labels += "[a%d]" % i
    # A silent track as long as the video, so the ending is never clipped.
    graph.append("anullsrc=cl=stereo:r=48000:d=%.3f[a0]" % tl["length"])
    graph.append("[a0]%samix=inputs=%d:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5[a]"
                 % (labels, len(tl["scenes"]) + 1))
    run(cmd + ["-filter_complex", ";".join(graph), "-map", "[v]", "-map", "[a]",
               "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", project.final],
        cwd=project.out)

    light = project.final.with_name(project.final.stem + " - share.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-i", project.final, "-vf", "scale=1280:-2:flags=lanczos",
         "-c:v", "libx264", "-crf", "27", "-preset", "medium", "-c:a", "aac", "-b:a", "96k",
         "-movflags", "+faststart", light])
    for f in (project.final, light):
        print("  video  %s  (%.1f MB)" % (f, f.stat().st_size / 1e6))


def check(project, columns=3):
    """Contact sheet (one frame per cue) plus the checks a machine can do."""
    tl, voice = project.load("timeline.json"), project.load("voice.json")
    used = {s["id"] for s in tl["scenes"]}
    problems = ["scene %s is in the script but was never recorded" % s for s in project.scenes if s not in used]
    real = duration(project.final)
    if abs(real - tl["length"]) > 0.5:
        problems.append("the video lasts %.1f s and should last %.1f s" % (real, tl["length"]))
    ends = [s["start"] for s in tl["scenes"][1:]] + [tl["length"]]
    for s, end in zip(tl["scenes"], ends):
        quiet = end - s["start"] - voice[s["id"]]["duration"]
        if quiet > 3:
            problems.append("%.1f s of silence after %s" % (quiet, s["id"]))

    qa = project.out / "qa"
    qa.mkdir(exist_ok=True)
    for f in qa.glob("*.png"):
        f.unlink()
    shots = []
    for s in tl["scenes"]:
        v = voice[s["id"]]
        # A second after each cue: by then the click or the frame must be there.
        shots += [s["start"] + t + 1 for t in sorted(v["cues"].values())] or [s["start"] + v["duration"] * .7]
    for i, t in enumerate(shots):
        run(["ffmpeg", "-y", "-v", "error", "-ss", "%.2f" % t, "-i", project.final,
             "-frames:v", "1", "-vf", "scale=800:-1", qa / ("%02d.png" % i)])
    sheet = project.out / "contact-sheet.png"
    run(["ffmpeg", "-y", "-v", "error", "-i", qa / "%02d.png", "-vf",
         "tile=%dx%d:padding=10:margin=10:color=0x11151f" % (columns, -(-len(shots) // columns)),
         "-frames:v", "1", sheet])
    print("  sheet  %s" % sheet)
    for p in problems:
        print("  !      " + p)
    print("  check  %s" % ("%d problem(s)" % len(problems) if problems else "ok, now look at the sheet"))
    return not problems

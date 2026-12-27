"""Subtitles timed with the spoken words."""
import re

from .voice import time_at

LINE = 46       # characters per line


def chunks(text, limit=LINE * 2 - 8):
    """Split into readable pieces: [(character position, piece)]."""
    out, start, end = [], None, 0
    for m in re.finditer(r"\S+", text):
        if start is not None and m.end() - start > limit:
            out.append((start, text[start:end]))
            start = None
        if start is None:
            start = m.start()
        end = m.end()
        piece = text[start:end]
        if piece[-1] in ".!?…" or (piece[-1] in ",;:" and len(piece) > limit * .55):
            out.append((start, piece))
            start = None
    if start is not None:
        out.append((start, text[start:end]))
    return out


def two_lines(piece):
    spaces = [m.start() for m in re.finditer(" ", piece)]
    if len(piece) <= LINE or not spaces:
        return [piece]
    cut = min(spaces, key=lambda i: abs(i - len(piece) / 2))
    return [piece[:cut], piece[cut + 1:]]


def events(project, timeline, voice):
    """[(start, end, [lines])] in seconds of the finished video. Cards have none."""
    out = []
    for sc in timeline["scenes"]:
        if sc["card"]:
            continue
        v, text = voice[sc["id"]], project.scenes[sc["id"]]["text"]
        parts = chunks(text)
        starts = [time_at(i, v["words"], text, v["duration"]) for i, _ in parts] + [v["duration"]]
        for (_, piece), a, b in zip(parts, starts, starts[1:]):
            out.append((sc["start"] + a, sc["start"] + b, two_lines(piece)))
    return out


def _stamp(t, short=False):
    ms = round(t * 1000)
    h, m, s, ms = ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000
    if short:
        return "%d:%02d:%02d.%02d" % (h, m, s, ms // 10)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def srt(evs):
    return "\n".join("%d\n%s --> %s\n%s\n" % (i, _stamp(a), _stamp(b), "\n".join(ls))
                     for i, (a, b, ls) in enumerate(evs, 1))


ASS_HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Segoe UI,44,&H00FFFFFF,&H00000000,&H241F1511,-1,4,0,14,2,80,80,44,1

[Events]
Format: Layer, Start, End, Style, Text
"""


def ass(evs):
    return ASS_HEAD + "".join("Dialogue: 0,%s,%s,S,%s\n" % (
        _stamp(a, True), _stamp(b, True), r"\N".join(ls)) for a, b, ls in evs)

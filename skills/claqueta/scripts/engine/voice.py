"""Script -> one mp3 per scene, plus the second at which each word is spoken."""
import asyncio
import hashlib
import json

from .project import duration


def locate(text, words):
    """Attach to each spoken word its character position in the text."""
    out, pos, low = [], 0, text.lower()
    for w in words:
        i = low.find(w["text"].lower(), pos)
        if i < 0:       # the voice engine rewrote it (numbers, symbols)
            continue
        pos = i + len(w["text"])
        out.append({"at": i, "end": pos, "t": w["t"]})
    return out


def time_at(char, words, text, total):
    """When the voice reaches that character."""
    for w in words:
        if w["end"] > char:
            return w["t"]
    return total * char / max(1, len(text))


async def _speak(text, voice, rate, path):
    import edge_tts
    words = []
    with open(path, "wb") as f:
        async for c in edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary").stream():
            if c["type"] == "audio":
                f.write(c["data"])
            elif c["type"] == "WordBoundary":
                words.append({"text": c["text"], "t": round(c["offset"] / 1e7, 3)})
    return words


def generate(project):
    rate = project.script.get("rate", "-4%")
    old = project.load("voice.json") if (project.out / "voice.json").exists() else {}
    data = {}
    for sid, sc in project.scenes.items():
        path = project.audio / (sid + ".mp3")
        key = hashlib.sha1(json.dumps([sc["text"], project.voice, rate]).encode()).hexdigest()
        if old.get(sid, {}).get("key") == key and path.exists():
            words, total, state = old[sid]["words"], old[sid]["duration"], "kept"
        else:
            words = locate(sc["text"], asyncio.run(_speak(sc["text"], project.voice, rate, path)))
            total, state = duration(path), "new"
        data[sid] = {"key": key, "duration": total, "words": words,
                     "cues": {c: time_at(i, words, sc["text"], total) for c, i in sc["cues"].items()}}
        print("  voice  %-14s %5.1f s  %s" % (sid, total, state))
    project.save("voice.json", data)
    print("  narration: %.1f s" % sum(d["duration"] for d in data.values()))

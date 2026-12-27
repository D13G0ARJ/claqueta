"""A video folder: which script to use and where its files go."""
import json
import re
import subprocess
from pathlib import Path

CUE = re.compile(r"\{(\w+)\}")
DEFAULT_VOICE = {"es": "es-MX-DaliaNeural", "en": "en-US-AvaNeural"}


def split_cues(text):
    """'Press {save}Save' -> ('Press Save', {'save': 6})."""
    clean, cues, last = "", {}, 0
    for m in CUE.finditer(text):
        clean += text[last:m.start()]
        if m[1] in cues:
            raise ValueError("cue {%s} appears twice in: %s" % (m[1], text))
        cues[m[1]] = len(clean)
        last = m.end()
    return clean + text[last:], cues


def run(cmd, cwd=None):
    """Run a tool quietly; show its last lines only if it fails."""
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise SystemExit("%s failed:\n%s" % (cmd[0], r.stderr[-1500:]))
    return r.stdout


def duration(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", path]).strip())


class Project:
    def __init__(self, folder, lang=None):
        self.folder = Path(folder).resolve()
        found = sorted(self.folder.glob("script*.json"))
        if not found:
            raise SystemExit("No script.json or script.<lang>.json in %s" % self.folder)
        if not lang and len(found) > 1:
            raise SystemExit("Several scripts here, choose one with --lang: "
                             + ", ".join(p.name for p in found))
        path = self.folder / ("script.%s.json" % lang) if lang else found[0]
        if not path.exists():
            raise SystemExit("Missing %s" % path)
        self.script = json.loads(path.read_text(encoding="utf-8"))
        self.lang = self.script.get("lang") or lang or "en"
        self.out = self.folder / "out" / self.lang
        self.audio = self.out / "audio"
        self.audio.mkdir(parents=True, exist_ok=True)

        self.scenes = {}
        for sc in self.script["scenes"]:
            if sc["id"] in self.scenes:
                raise SystemExit("Scene id used twice: " + sc["id"])
            text, cues = split_cues(sc["text"])
            self.scenes[sc["id"]] = {"text": text, "cues": cues}

    @property
    def voice(self):
        return self.script.get("voice") or DEFAULT_VOICE.get(self.lang, DEFAULT_VOICE["en"])

    @property
    def mobile(self):
        return self.script.get("device") == "mobile"

    @property
    def raw(self):
        return self.out / "raw.webm"

    @property
    def final(self):
        name = re.sub(r'[\\/:*?"<>|]', "", self.script.get("title", self.folder.name))
        return self.out / (name + ".mp4")

    def load(self, name):
        path = self.out / name
        if not path.exists():
            step = {"voice.json": "voice", "timeline.json": "record"}[name]
            raise SystemExit("%s is missing: run the '%s' step first" % (name, step))
        return json.loads(path.read_text(encoding="utf-8"))

    def save(self, name, data):
        (self.out / name).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

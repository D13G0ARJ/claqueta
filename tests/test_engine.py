"""Fast checks of the timing logic. No browser, no network, no ffmpeg."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "claqueta"
sys.path.insert(0, str(SKILL / "scripts"))

from engine.project import Project, split_cues  # noqa: E402
from engine.render import kept  # noqa: E402
from engine.subtitles import chunks, events, srt, two_lines  # noqa: E402
from engine.voice import locate, time_at  # noqa: E402

VIDEOS = [ROOT / "examples" / "brote" / "video", SKILL / "assets" / "template"]


def test_cues_are_not_spoken():
    assert split_cues("Press {save}Save now{end}") == ("Press Save now", {"save": 6, "end": 14})


def test_repeated_cue_is_rejected():
    with pytest.raises(ValueError):
        split_cues("{a}one {a}two")


def test_cue_time_is_the_time_of_its_word():
    text, cues = split_cues("Pulsa {save}Guardar y listo")
    words = locate(text, [{"text": "Pulsa", "t": .1}, {"text": "Guardar", "t": .6}, {"text": "listo", "t": 1.4}])
    assert time_at(cues["save"], words, text, 2) == .6


def test_word_rewritten_by_the_voice_does_not_break_the_rest():
    words = locate("Hay 20 plantas", [{"text": "Hay", "t": 0}, {"text": "veinte", "t": .3}, {"text": "plantas", "t": .8}])
    assert [w["t"] for w in words] == [0, .8]


def test_repeated_words_keep_their_order():
    words = locate("riega hoy, riega bien", [{"text": "riega", "t": 0}, {"text": "hoy", "t": 1}, {"text": "riega", "t": 2}])
    assert [w["at"] for w in words] == [0, 6, 11]


def test_cuts_leave_the_right_stretches():
    assert kept(0, [[0, 1], [4, 6]], 10) == [(1, 4), (6, 10)]
    assert kept(.5, [[2, 3]], 5) == [(.5, 2.5), (3.5, 5.5)]


def test_adjacent_cuts_leave_nothing_between():
    assert kept(0, [[0, 1], [1, 2]], 3) == [(2, 3)]


def test_subtitles_lose_no_words():
    text = "Una frase corta. " + "Otra bastante más larga, con comas y muchas palabras seguidas " * 3
    parts = chunks(text)
    assert " ".join(p for _, p in parts).split() == text.split()
    assert all(text[i:i + len(p)] == p for i, p in parts)
    assert all(len(line) <= 60 for _, p in parts for line in two_lines(p))


def test_cards_have_no_subtitles(tmp_path):
    (tmp_path / "script.json").write_text(json.dumps({"scenes": [
        {"id": "a", "text": "Card."}, {"id": "b", "text": "Scene."}]}), encoding="utf-8")
    voice = {k: {"words": [], "duration": 1.5} for k in "ab"}
    timeline = {"scenes": [{"id": "a", "start": 0, "card": True}, {"id": "b", "start": 2, "card": False}]}
    evs = events(Project(tmp_path), timeline, voice)
    assert srt(evs) == "1\n00:00:02,000 --> 00:00:03,500\nScene.\n"


@pytest.mark.parametrize("folder", VIDEOS, ids=lambda p: p.parent.name)
def test_languages_share_scenes_cues_and_labels(folder):
    es, en = (json.loads((folder / ("script.%s.json" % x)).read_text(encoding="utf-8")) for x in ("es", "en"))

    def shape(s):
        return [(c["id"], list(split_cues(c["text"])[1])) for c in s["scenes"]], sorted(s["labels"]), sorted(s["cards"])

    assert shape(es) == shape(en)


def test_versions_match():
    plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert "## " + plugin["version"] in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")

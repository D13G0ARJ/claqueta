"""Brote: add a plant and water it. One recording script, two languages."""


def record(s):
    s.card("intro", scene="01_intro")

    s.goto("/?lang=" + s.project.lang, wait="#due-list")
    with s.scene("02_today"):
        s.cue("count")
        s.mark("#due", label="count", number=1)
        s.point("#due")
        s.cue("list")
        s.clear()
        s.mark("#due-list", label="list", number=2)
        s.point("#due-list")

    with s.scene("03_new"):
        s.cue("button")
        s.click("#new-plant")
        s.cue("name")
        s.type(s.project.script["plant"], "#name")
        s.cue("kind")
        s.click("[data-kind=cactus]")

    with s.scene("04_warning"):
        s.cue("hint")
        s.mark("#hint", label="hint", color=s.WARN)
        s.cue("days")
        s.clear()
        s.type("20", "#days", replace=True)
        s.cue("save")
        s.click("#save")

    with s.scene("05_water"):
        s.cue("added")
        frame = s.mark("#due-list li", label="added", color=s.RESULT)
        s.cue("water")
        s.clear(frame)
        s.click(".water")
        s.cue("history")
        s.mark("#history", label="history", color=s.RESULT, dim=True)

    s.card("outro", scene="06_outro")

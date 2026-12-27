"""What happens on screen. The words live in script.<lang>.json."""


def record(s):
    s.card("intro", scene="01_intro")

    s.goto("/", wait="h1")
    with s.scene("02_main"):
        s.cue("title")                          # when the voice says it...
        s.mark("h1", label="title", number=1)   # ...frame it
        s.point("h1")

    s.card("outro", scene="03_outro")

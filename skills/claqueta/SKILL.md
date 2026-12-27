---
name: claqueta
description: Produce narrated videos of any web app by driving the real app with Playwright (visible cursor that travels to every click, colour frames around whatever the voice names), AI narration and ffmpeg (subtitles, 1080p and a light copy). Use when someone asks for a demo, tutorial, walkthrough, training, onboarding or presentation video of their web app or project, or a series of them, in any language. Also in Spanish - "video para presentar mi proyecto", "video tutorial", "video de capacitación", "demo de mi sistema", "explica este módulo en video". Not for motion graphics or ads without a real app on screen.
---

# Claqueta: narrated videos of real web apps

The app is driven by a script, so when it changes you run the script again
instead of recording by hand. The narration is in charge: the voice is generated
first and every click waits for the word that names it.

Speak and narrate in the user's language. Before writing your first
`record.py`, read the whole guide: `references/guide.en.md`, or
`references/guide.es.md` in Spanish (same content).

## Commands

`<skill>` is the folder of this file.

```bash
python <skill>/scripts/claqueta.py doctor             # what is missing
python <skill>/scripts/claqueta.py new   videos/1-x   # start from the template
python <skill>/scripts/claqueta.py all   videos/1-x --lang en
```

`all` = `voice` + `record` + `render` + `check`. Run them one by one while
tuning: `voice` only regenerates the scenes whose text changed, and changing
subtitles only needs `render`. Results go to `<video>/out/<lang>/`.

## Workflow

1. **`doctor`.** If something is missing, say so and offer to install it before
   promising a video.
2. **Know the app from its code.** Confirm that every button or field you plan
   to narrate exists, is enabled, and note its exact label and a stable selector.
3. **Write the scripts first** (all of them, if it is a series) and get them
   approved. Changing a sentence is cheap now and costs a new take later.
4. **Prepare safe data.** Record against a disposable copy with made-up names.
   Never show real people, emails, tokens or customer data. Never use production.
5. **Make one pilot**, get it approved, then make the rest in the same style.
6. **Open `contact-sheet.png` and really look at it.** One frame per cue, a
   second after the voice names it. The automatic checks do not replace this.
7. If the app itself turns out to be confusing on camera, propose fixing the
   app and recording again. Do not hide it.

## What a good video always has

- The cursor travels to whatever it presses. Use `s.click()`, never
  `page.click()`, which teleports.
- Whatever the voice names gets a frame with a short label, exactly then
  (`s.cue()` followed by `s.mark()`). One frame at a time, two at most.
- One meaning per colour: `s.LOOK` blue, look here; `s.RESULT` green, this is
  how it ends up; `s.WARN` amber, careful; `s.WRONG` red, something failed.
- Short: 1 to 2.5 minutes, one task per video. Long flows become a series and
  each video announces the next one.
- The voice speaks like a colleague, uses the labels exactly as they appear on
  screen, says why and not just where, and never mentions what is not shown.

## A scene

```json
{ "id": "03_new", "text": "To add one, press {button}New plant and {name}give it a name." }
```

```python
with s.scene("03_new"):
    s.cue("button")            # waits until the voice says "New plant"
    s.click("#new-plant")
    s.cue("name")
    s.type("Window cactus", "#name")
```

`{button}` is a cue: it is never spoken, it only marks a moment. The same
`record.py` therefore works for every language: one `script.<lang>.json` each.

## When something fails

- `not on screen`: open `out/<lang>/failed.png` before touching the selector.
- `{cue} is N s late`: there are more actions than words. Lengthen the
  sentence, move the cue later, or put slow steps inside `with s.skip():`.
- `N s of silence after`: a wait was recorded. Wrap it in `s.skip()`.

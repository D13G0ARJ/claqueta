# Claqueta guide

[Español](guide.es.md)

1. [How it works](#1-how-it-works)
2. [The video folder](#2-the-video-folder)
3. [Writing the script](#3-writing-the-script)
4. [Recording: everything `s` can do](#4-recording-everything-s-can-do)
5. [Safe data](#5-safe-data)
6. [Series](#6-series)
7. [Review before delivering](#7-review-before-delivering)
8. [Pitfalls](#8-pitfalls)

## 1. How it works

| Step | Reads | Writes |
| --- | --- | --- |
| `voice` | `script.<lang>.json` | one mp3 per scene and the second of every word (`voice.json`) |
| `record` | `record.py`, `voice.json` | the tape (`raw.webm`) and what happened when (`timeline.json`) |
| `render` | tape, voices, timeline | 1080p MP4, a light 720p copy, `.srt` subtitles |
| `check` | the final video | `contact-sheet.png` and warnings |

**The narration is in charge.** Each scene lasts as long as its voice and each
action waits for its word. Change a sentence and everything is timed again.

**The clapperboard.** Before the first scene the page flashes once. `render`
looks for that flash on the tape to line it up with the clock, then cuts it out.

## 2. The video folder

```
1-first-steps/
  script.en.json     what is said, cards and labels
  script.es.json     optional: the same video in another language
  record.py          what is done on screen
  out/en/            everything generated (do not commit it)
```

Fields of the script:

| Field | What for |
| --- | --- |
| `lang`, `locale` | language of the video and of the browser |
| `title` | name of the final file |
| `voice`, `rate` | any voice from `edge-tts --list-voices`; `-4%` is a little slower |
| `base_url` | where the app is running, e.g. `http://localhost:8000` |
| `serve` | instead of `base_url`: a static folder that Claqueta serves itself |
| `device` | `"mobile"` records a 390×844 phone, centred on the 1080p canvas |
| `accent` | colour of the cards |
| `subtitles` | `false` to keep them only in the `.srt` |
| `cards` | `kicker`, `title`, `text` and `points` of each card |
| `labels` | texts of the frames, by key |
| `scenes` | list of `id` + `text` with `{cues}` |

You can add your own fields, such as what gets typed in each language, and read
them with `s.project.script["my_field"]`.

## 3. Writing the script

- Talk like a colleague explaining, not like a manual.
- One idea per scene. If it goes past 20 seconds, split it.
- Name buttons **exactly as they appear**: "press Save draft", not "save it".
- Say why: "add the date, because reminders depend on it".
- Do not promise anything that is not seen on screen.
- Put the cue right before the word that names the thing.
- Leave words between two cues. A click takes about 1.4 seconds and typing a
  short name about 2.
- Close with two to four points people can act on.

## 4. Recording: everything `s` can do

`record.py` has a single function, `record(s)`. Things are found by CSS, by the
text people read, or both.

| Call | What it does |
| --- | --- |
| `s.card("intro", scene="01_intro")` | full-screen card while its scene is narrated |
| `with s.scene("02_x"):` | starts the narration; on exit waits for it to end and clears the frames |
| `s.cue("name")` | waits until the voice reaches `{name}` |
| `s.goto("/path", wait="#list")` | opens a page and waits for something; loading is cut |
| `s.click("#save")` | travels and clicks |
| `s.point(text="Total")` | takes the cursor there without clicking |
| `s.type("Ana", "#name", replace=True)` | types at human speed; `replace` overwrites |
| `s.select("#country", "ES")` | native dropdown, opened so it can be seen |
| `s.mark("#total", label="total", number=1)` | frame with a label |
| `s.clear()` | removes the frames |
| `s.wait(text="Saved")` | waits for something visible |
| `with s.skip():` | what happens inside is cut from the video |
| `s.pause(0.5)` | seconds |
| `s.page` | the Playwright page, for everything else |

Options to find things: `nth=1` the second one; `up=2` climbs two parents, to
frame a whole card and not only its title; `within="#sidebar"` or
`within={"css": ".card", "text": "Ana"}` searches only inside it.

Options of `mark`: `color=s.LOOK | s.RESULT | s.WARN | s.WRONG`, `dim=True`
darkens the rest (save it for the most important moment), `pad=6`.

**Signing in off camera**

```python
with s.skip():
    s.page.goto(s.base + "/login")
    s.page.fill("#email", os.environ["DEMO_EMAIL"])
    s.page.fill("#password", os.environ["DEMO_PASSWORD"])
    s.page.click("button[type=submit]")
    s.wait(text="Welcome")
```

Keep credentials in environment variables, never in the script.

**Something slow between two actions**

```python
s.click("#generate")
with s.skip():
    s.wait(text="Report ready", timeout=60)
```

A cut inside a scene also pauses the narration clock. The voice stays aligned.

## 5. Safe data

A video travels further than you expect and cannot be taken back.

- Record against a **disposable copy**, never against production.
- Make up the people, companies, emails (`@example.com`) and amounts.
- Any script that anonymises data must **stop if the database is not the copy**.
- Prepare one script that creates the scenario and another that resets it.
- Fix the dates of the scenario, so a new take looks the same.
- Look at the corners too: the signed-in user, notifications, the URL of a link.

## 6. Series

```
videos/
  SCRIPTS.md         every script, to approve before recording
  1-first-steps/     script.en.json  record.py
  2-invite-people/   script.en.json  record.py
```

Same voice, same colours and the same accent in all of them. The kicker says
where you are ("Video 2 of 5") and the closing card announces the next one.
Shared helpers (sign-in, scenario) can live in a module next to the folders.

## 7. Review before delivering

Open `contact-sheet.png` and go cue by cue:

- [ ] The screen shows what the subtitle says.
- [ ] The cursor is visible and next to what is being named.
- [ ] Frames surround the right thing and do not hide what matters.
- [ ] No real data anywhere.
- [ ] Cards are complete and without typos.

Then watch the whole video once with sound. Names and acronyms are sometimes
mispronounced: write them in the script as they sound.

## 8. Pitfalls

1. **Narrating what does not exist.** The button was in the code, but disabled.
   Check the running app before writing.
2. **Text transformed by CSS.** With `text-transform: uppercase`, the visible
   text is in capitals: search for it in capitals.
3. **Pop-ups and tours.** They cover everything and swallow the clicks. Close
   them inside `s.skip()` or set their flag in `localStorage`.
4. **Reactive frameworks.** After saving, forms reset themselves. Wait for the
   result to be visible before the next action.
5. **SPA navigation does not trigger `load`.** Wait for something that only the
   new page has.
6. **Components that look native but are not.** Inspect the real DOM: a
   "checkbox" may be a `<div>`.
7. **Toggles.** If it is already on, your click turns it off. Check
   `aria-pressed` or `aria-checked` first.
8. **Menus that close by themselves** when the app refreshes. Narrate them in a
   short scene, or stop the refresh in the test environment.
9. **Downloads, printing and full screen are not recorded.** Frame the button
   and name it, but do not press it.
10. **Development servers are slow at first.** Open each page once before
    recording.
11. **Phone and desktop in the same video.** The canvas is fixed when recording
    starts: make two videos and join them.

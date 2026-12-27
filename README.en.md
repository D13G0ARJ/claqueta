<div align="center">

<img src="docs/media/banner-en.png" alt="Claqueta: your app, explained on video" width="100%">

[![Tests](https://github.com/D13G0ARJ/claqueta/actions/workflows/tests.yml/badge.svg)](https://github.com/D13G0ARJ/claqueta/actions/workflows/tests.yml)
![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-11151f)
![MIT license](https://img.shields.io/badge/license-MIT-11151f)

[Español](README.md) · **English**

</div>

Claqueta (Spanish for *clapperboard*) is a [Claude Code](https://claude.com/claude-code) skill that makes narrated videos of your web app. It opens the real app, walks through it on its own, points at whatever it is explaining and hands you an MP4 with voice and subtitles.

Use it to present a project, teach people how to use it or explain a new feature. When your app changes, there is no recording by hand again: you run the script once more.

<div align="center">
<img src="docs/media/demo-en.gif" alt="The cursor presses Water and a green frame points at the watering logged in the history" width="820">

[Watch the full example with sound](docs/media/brote-en.mp4)
</div>

## What you get

| | |
| --- | --- |
| **A cursor you can see** | It travels to every button and leaves a ripple when it clicks. |
| **Frames that follow the voice** | Whatever is named gets surrounded at that very moment. |
| **A natural voice** | Neural voices in dozens of languages, no API key. |
| **One video, several languages** | The recording is written once; only the script changes. |
| **Ready to share** | 1080p, a light 720p copy and `.srt` subtitles. |
| **Quality control** | A contact sheet with one frame per key moment. |

<table>
<tr>
<td width="50%"><img src="docs/media/en-1.png" alt="Blue frame around the list of plants"><br><b>Blue:</b> look here</td>
<td width="50%"><img src="docs/media/en-2.png" alt="Amber frame around a notice in the form"><br><b>Amber:</b> careful with this</td>
</tr>
<tr>
<td><img src="docs/media/en-3.png" alt="Green frame on the history, with everything else darkened"><br><b>Green:</b> this is the result</td>
<td><img src="docs/media/en-4.png" alt="Closing card with three points"><br><b>Cards</b> to open and close, included</td>
</tr>
</table>

## Install

**1. Add the skill** from Claude Code:

```
/plugin marketplace add D13G0ARJ/claqueta
/plugin install claqueta@claqueta
```

**2. Install what it runs on:**

```bash
pip install playwright edge-tts
python -m playwright install chromium
```

And [ffmpeg](https://ffmpeg.org/download.html): `winget install ffmpeg` on Windows, `brew install ffmpeg` on macOS or `sudo apt install ffmpeg` on Linux.

<details>
<summary>Install without the plugin</summary>

Copy the [skills/claqueta](skills/claqueta) folder into `~/.claude/skills/`.

</details>

## Use it

With your app running, ask Claude Code inside the project:

> Make a two-minute video to present this project. The app runs on http://localhost:3000.

Claude reads your code, proposes the script for you to approve, records, edits and reviews the result with you. More ideas:

> Make a series of three videos that teach the dashboard to someone starting today.

> I changed the sign-up form. Record video 2 again.

> Make the Spanish version of this video.

## How it works

```mermaid
flowchart LR
  A[Script] -->|voice| B[Narration with the<br>second of every word]
  B -->|record| C[Your app, driven<br>by Playwright]
  C -->|render| D[MP4 with voice<br>and subtitles]
  D -->|check| E[Contact<br>sheet]
```

The voice is generated first and everything else follows it. In the script you mark a moment in braces:

```json
{ "id": "03_new", "text": "To add one, press {button}New plant." }
```

and in the recording you say what happens when the voice gets there:

```python
with s.scene("03_new"):
    s.cue("button")          # waits until the voice says "New plant"
    s.click("#new-plant")
```

It also works without Claude Code, from the terminal:

```bash
git clone https://github.com/D13G0ARJ/claqueta && cd claqueta
python skills/claqueta/scripts/claqueta.py doctor
python skills/claqueta/scripts/claqueta.py all examples/brote/video --lang en
```

Everything else is in the [full guide](skills/claqueta/references/guide.en.md).

## What is in the repository

```
skills/claqueta/
  SKILL.md          instructions for Claude
  references/       full guide, in English and Spanish
  scripts/          the engine: voice, recording, editing and review
  assets/template/  starting point for a new video
examples/brote/     a made-up app and its video in two languages
tests/              checks of the timing logic
```

## Before you record

- **Use made-up data.** Record against a test copy, never with real customer or user information.
- **The narration text leaves your computer.** `edge-tts` sends it to Microsoft's online voice service. It is an unofficial tool: check the terms if your use is commercial. The video of your app is recorded and edited on your own machine.
- **Web apps only.** It does not record desktop programs, downloads or system windows.

## Contributing

Reports and improvements are welcome. If a recording fails, attach the command output and `failed.png`, without private data. Run `pytest` before sending a change.

## License

[MIT](LICENSE). The videos you make are yours.

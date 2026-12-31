# Claude Shorts Studio

Turn a one-line idea into a vertical animated story with Claude Code. Direct a cast of 33 blocky characters, sync a joke to a spoken word, and export an MP4 with captions and sound effects.

[![Four frames from The Wave showing the rule, the test, Mia's reaction and the principal waving back](Preview.jpg)](The-Wave.mp4)

**[Watch The Wave](The-Wave.mp4)** · 9.25 seconds · 540 × 960 preview · English narration

> In this town, waving knocks your best friend over. Max waves at Mia. She doesn't move. Someone down the hall does.

## Make your first short

1. On Windows, install **[Python 3.12](https://www.python.org/downloads/)**, **[Node.js](https://nodejs.org/)** and **[Blender](https://www.blender.org/download/)**. Use [Claude Code](https://claude.com/product/claude-code) to write and direct new stories. The included demo can run without Claude.
2. Click **Code → Download ZIP**, then **Extract All**. Use a short folder path such as `C:\Shorts`. Leave the files inside `packages` together.
3. Double-click **Setup.cmd** once. It checks the packages, extracts the tools and sets up the local dependencies. Double-click **Studio.cmd** to render the demo, or play the included MP4 to see it immediately.
4. Open the folder that contains **CLAUDE.md** in Claude Code. Try this prompt.

> /make-short In this town, saying "sorry" makes you swap places with the person you hurt. Make a 20-second school comedy. Show the swap in the first second. Use a single-word caption for each spoken word, a whoosh on each swap, and a surprise ending. Render the preview, check the frames and make the final MP4.

Find the finished video in **exports**. Town previews are 540 × 960. Final renders are 1080 × 1920. The review folder contains numbered frames and an audio report.

## Pick a style

| Tool | What it does | Try it |
|---|---|---|
| Town Story Engine | Stages the cast, animates scenes in Blender, aligns English narration and draws captions | “Make a town where the last person to laugh becomes the teacher.” |
| Claude Animated Shorts | Supplies an illustrated Three.js world, camera and lighting examples, and the frame review used on town exports | “Make an illustrated short about a cloud that follows one kid indoors.” |
| Earshot | Synthesizes sound effects locally and places them on words in the script | “Give the first wave a soft whoosh and the last fall a spring sound.” |

The town workflow is ready to render from a staged plan. The illustrated workflow gives Claude an editable Remotion template. Its included bridge example is visual only. New cartoon stories need their own scenes and audio. Optional background props are skipped if their models are absent.

## Direct a scene

Each town story lives in `projects/<name>/plan.json`. Duplicate `projects/the-wave` before editing. The narrator reads each beat's `text` in order. Each action and effect can start on a word, counting from `w0`. For “So Max waved at Mia,” the wave starts at `w2`.

| In PowerShell from this folder | Result |
|---|---|
| `.\Studio.cmd doctor` | Check Blender, Python, FFmpeg and FFprobe |
| `.\Studio.cmd cast` | List the available characters |
| `.\Studio.cmd check the-wave` | Prepare the voice, test the camera and check the staging |
| `.\Studio.cmd preview the-wave` | Render a preview and review sheets |
| `.\Studio.cmd final the-wave --jobs 1` | Render in full HD with one Blender job to reduce GPU memory use |
| `npm run still` | Render one frame of the illustrated bridge example |
| `npm run cartoon` | Open the illustrated composition in Remotion Studio |
| `.\Studio.cmd qa exports/cartoon.mp4` | Check an existing vertical MP4 |

**Voice and privacy.** By default, the town runner sends the script to Microsoft Edge TTS. For a local recording, put one matching `voice.wav`, `voice.mp3` or `voice.m4a` alongside your plan. Keep that recording and any keys out of Git. The demo needs no API keys. The first dependency install and first Remotion browser download need internet access.

**If setup stops**, check that you're using 64-bit Python 3.12, Node with npm, and Blender. Run Setup.cmd again. A slow GPU can use `--jobs 1`. If a check names a beat, ask Claude to fix that beat and run the check again.

<details>
<summary>Manual setup for macOS or Linux</summary>

Install Python 3.12, Blender, Node with npm, FFmpeg and FFprobe. Run from the extracted folder. Windows is the tested platform.

```sh
python3.12 -m venv .venv
.venv/bin/python unpack.py
.venv/bin/python -m pip install -r requirements.txt
npm ci
.venv/bin/python studio.py doctor
.venv/bin/python studio.py preview the-wave
```

</details>

## Credits and source files

The [source packages](packages/) include Town Story Engine by its contributors, Earshot by Leon Lin, and Claude Animated Shorts by Mr omi. Each project retains its own MIT license and asset notices. The illustrated reference frames and sheets are for private style study only. Keep them out of published videos. See [CLAUDE.md](CLAUDE.md) for the production workflow.

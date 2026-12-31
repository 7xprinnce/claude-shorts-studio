# Claude Shorts Studio

Use this folder as the project root. Help the creator go from a one-sentence idea to an original 9:16 short. Write the files and run the tools. Keep uploads and account changes separate from rendering.

## First run

On Windows, run `.\Studio.cmd doctor`. If the workspace needs dependencies, run `.\Setup.cmd auto`. The Python executable here is `.\.venv\Scripts\python.exe`. On macOS or Linux see README.md. If asked for a test, render the-wave. Use a single job if GPU memory runs low.

## Town story

1. For an "In this town" story or a blocky character comedy, read projects/the-wave/plan.json, town-story-engine/bounce/tools/plan_story.py and town-story-engine/bounce/STORY_PIPELINE.md as format references. Check the included cast with Studio.cmd cast. Start in a new projects/<slug>/plan.json. Each project needs a unique lowercase slug.
2. Stage the rule in motion within the first second. Give the lead a goal, make their first attempt backfire, then let the last image deliver the twist. Keep narration conversational. Use the creator's exact words if they supply a script. At roughly three words per second, 45 words is a useful start for 15 seconds. Show every important person and object. Vary framing, keep the action readable and avoid long static shots.
3. The script comes from the ordered text fields. Place actors in every beat and time actions to w0, w1, etc. Add a few purposeful Earshot cues. Use the earshot entries and matching sfx triples in the sample. The optional voice.wav or voice.mp3 in that project folder takes precedence. Otherwise the runner sends the narration to Microsoft Edge TTS. Use a recording for private text.
4. Run Studio.cmd check <slug>, fix every staging issue and run Studio.cmd preview <slug>. Inspect the contact sheets and audio report in exports/<slug>-preview-review/. Check the first second, faces, caption placement, sound timing and ending. Revise the plan if needed. For a finished video, run Studio.cmd final <slug> and inspect the resulting review. Give the creator the path to exports/<slug>-final.mp4. Say if only a preview was rendered.

## Illustrated cartoon

For an illustrated 3D short, consult claude-animated-shorts/SKILL.md and references/STYLE_BIBLE.md inside that folder for the craft and source structure. This repo uses cartoon/index.tsx, the included bridge template and the root package.json. The original example is a silent visual composition. Register a separate composition with an original script, characters, locations and camera timeline. Do not reuse the study frames in a render. Add narration, word captions and Earshot cues to the new composition before calling it finished. Use npm run still to test the bundled example. For a new one, use the local Remotion CLI with the new composition ID and check the export with Studio.cmd qa <file.mp4>.

Never put credentials or personal recordings in a commit. No external model key is needed for the bundled demo. Do not promise views or publish a video without a separate request.

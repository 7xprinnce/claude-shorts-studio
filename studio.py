"""Build a staged vertical story with Town Story Engine, Earshot and Animated Shorts."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
ENGINE = ROOT / "town-story-engine"
PROJECTS = ROOT / "projects"
EXPORTS = ROOT / "exports"
QA = ROOT / "claude-animated-shorts/templates/scripts/short_qa.py"
PY = sys.executable


def run(*args, capture=False):
    return subprocess.run([str(a) for a in args], cwd=ROOT, text=True,
                          stdout=subprocess.PIPE if capture else None, check=True).stdout


def configure():
    os.environ["PYTHONUTF8"] = "1"
    scripts = Path(PY).parent
    os.environ["PATH"] = str(scripts) + os.pathsep + os.environ["PATH"]
    if not shutil.which("ffmpeg"):
        import imageio_ffmpeg
        if sys.prefix == sys.base_prefix:
            sys.exit("Run Setup.cmd or install FFmpeg on PATH first.")
        name = "ffmpeg.exe" if os.name == "nt" else "ffmpeg"
        shutil.copy2(imageio_ffmpeg.get_ffmpeg_exe(), scripts / name)
    if not shutil.which("ffprobe"):
        for folder in (ROOT / "node_modules/@remotion").glob("compositor-*"):
            if shutil.which("ffprobe", path=str(folder)):
                os.environ["PATH"] += os.pathsep + str(folder)
                break
    if not shutil.which("ffprobe"):
        sys.exit("Run npm ci in the project folder, or install ffprobe on PATH.")
    EXPORTS.mkdir(exist_ok=True)


def validate(plan):
    if not isinstance(plan, dict) or not plan.get("beats") or not plan.get("cast"):
        raise ValueError("The plan needs a cast and staged beats.")
    for avatar in plan["cast"].values():
        if not re.fullmatch(r"[A-Za-z0-9_-]+", avatar) or not (
                ENGINE / "assets/avatars_classic" / avatar / "avatar.json").is_file():
            raise ValueError(f"Unknown classic avatar {avatar!r}. Run studio.cmd cast.")
    sounds = plan.get("earshot", {})
    for key, options in sounds.items():
        if not re.fullmatch(r"es_[a-z0-9_]+", key):
            raise ValueError(f"Use an es_ name like es_pop for {key!r}.")
        if not isinstance(options, dict) or not (options.get("sound") or options.get("want")):
            raise ValueError(f"{key} needs a sound ID or a description in want.")
        if not 0.05 <= float(options.get("seconds", 0.7)) <= 10:
            raise ValueError(f"Choose 0.05 to 10 seconds for {key}.")
    for i, beat in enumerate(plan["beats"]):
        words = beat.get("text", "").split()
        places = beat.get("place", {})
        if not words or not places or not beat.get("set") or set(places) - set(plan["cast"]):
            raise ValueError(f"Beat {i} needs narration, a set and placed cast members.")
        markers = []
        for entry in beat.get("do", []) + beat.get("shots", []):
            markers.append(entry.get("at", 0))
            if "who" in entry and entry["who"] not in places:
                raise ValueError(f"Beat {i} has no position for {entry['who']}.")
        for name, timing, gain in beat.get("sfx", []):
            if name.startswith("es_") and name not in sounds:
                raise ValueError(f"Beat {i} needs an earshot entry for {name}.")
            markers.append(timing)
        for marker in markers:
            if isinstance(marker, str):
                match = re.fullmatch(r"w(\d+)(?:[+-]\d*\.?\d+)?", marker)
                if not match or int(match[1]) >= len(words):
                    raise ValueError(f"Beat {i} has an invalid word cue {marker}. Count from w0.")
    return " ".join(" ".join(b["text"].split()) for b in plan["beats"])


def effects(plan, clip):
    from earshot.make import make
    import numpy as np
    import soundfile as sf
    dest = clip / "audio/earshot"
    dest.mkdir(parents=True, exist_ok=True)
    for key, spec in plan.get("earshot", {}).items():
        with tempfile.TemporaryDirectory(dir=dest) as tmp:
            wav = Path(tmp) / "take.wav"
            result = make(want=spec.get("want"), sound=spec.get("sound"),
                          out=str(wav), seed=8, mono=True, events=1)
            if not wav.exists():
                sys.exit(f"Earshot could not render {key} as a single sound. {result['summary']}")
            data, rate = sf.read(wav)
            # Keep the attack inside this cue even for a long ambience or slow whoosh.
            count = int(float(spec.get("seconds", 0.7)) * rate)
            if len(data) > count:
                start = min(len(data) - count, max(0, int(np.argmax(abs(data))) - count // 4))
                data = data[start:start + count].copy()
                fade = min(len(data) // 4, rate // 100)
                data[:fade] *= np.linspace(0, 1, fade)
                data[-fade:] *= np.linspace(1, 0, fade)
            sf.write(dest / (key + ".wav"), data, rate)
            print(f"{key} -> {result['sound']} ({len(data) / rate:.2f}s)", flush=True)


def quality(video, clip=None):
    info = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-of", "json",
                          video, capture=True))["streams"]
    v = next(s for s in info if s["codec_type"] == "video")
    if v["width"] * 16 != v["height"] * 9:
        sys.exit("Expected a vertical 9:16 video.")
    if clip and not any(s["codec_type"] == "audio" for s in info):
        sys.exit("The export is missing its audio track.")
    dest = EXPORTS / (video.stem + "-review")
    dest.mkdir(exist_ok=True)
    args = []
    if clip:
        n = 0
        cuts = []
        for seg in sorted((clip / "segs").iterdir(), key=lambda p: int(p.name)):
            frames = len(list((seg / "frames").glob("*.png")))
            if frames:
                cuts.append({"id": len(cuts) + 1, "a": n, "b": n + frames})
                n += frames
            if n >= int(v["nb_frames"]):
                break
        if n != int(v["nb_frames"]):
            sys.exit("Unexpected output length. Check the segment frames.")
        shots = dest / "shots.json"
        shots.write_text(json.dumps({"shots": cuts}), encoding="utf-8")
        args.append(shots)
    run(PY, QA, video, dest, *args)
    print("Review sheets and sound report:", dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", default="preview",
                        choices=["doctor", "cast", "check", "preview", "final", "qa", "effects"])
    parser.add_argument("name", nargs="?", default="the-wave", help="project folder or MP4 for qa")
    parser.add_argument("--jobs", type=int, choices=range(1, 9), default=2)
    parser.add_argument("--voice", default="en-US-AndrewNeural", help="Microsoft Edge voice name")
    parser.add_argument("--redo-voice", action="store_true")
    a = parser.parse_args()
    configure()
    if a.action == "qa":
        return quality(Path(a.name).resolve())
    app = ENGINE / "make_video.py"
    if a.action == "cast":
        return run(PY, app, "cast")
    if a.action == "doctor":
        sys.path.insert(0, str(ENGINE))
        import settings
        import cv2, edge_tts, pocketsphinx, scipy, soundfile
        from earshot import make
        print("Blender:", settings.blender_exe())
        for exe in ("ffmpeg", "ffprobe"):
            print(run(exe, "-version", capture=True).splitlines()[0])
        print("Python packages ready. Claude Code can now open this folder.")
        return
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,48}", a.name):
        sys.exit("Use a short lowercase project name with letters, digits, hyphens or underscores.")
    project = PROJECTS / a.name
    src = project / "plan.json"
    if not src.exists():
        sys.exit(f"Create {src} first. Use projects/the-wave as a starting point.")
    plan = json.loads(src.read_text(encoding="utf-8-sig"))
    script = validate(plan)
    name = "studio_" + a.name
    clip = ENGINE / "bounce/clips" / name
    if a.action == "effects":
        return effects(plan, clip)
    run(PY, app, "new", name, "--text", script, capture=True)
    (clip / "plan.json").write_text(json.dumps(plan, indent=2), encoding="utf-8")
    folder = clip / "audio"
    raw = folder / "vo_raw.mp3"
    cache = clip / "voice-source.json"
    recording = [p for p in project.glob("voice.*") if p.suffix.lower() in (".wav", ".mp3", ".m4a")]
    if len(recording) > 1:
        sys.exit("Leave one voice recording in the project folder.")
    source = [script, a.voice]
    if recording:
        source += [recording[0].name, recording[0].stat().st_mtime_ns]
    key = json.dumps(source)
    if a.redo_voice or not cache.exists() or cache.read_text() != key or not all(
            p.exists() for p in [folder / "vo.wav", clip / "timings.json"]):
        cache.unlink(missing_ok=True)
        if list(folder.glob("vo_raw.*")) and any(p != raw for p in folder.glob("vo_raw.*")):
            sys.exit(f"Move your custom narration to {project}/voice.wav before continuing.")
        if recording:
            run("ffmpeg", "-v", "error", "-y", "-i", recording[0], "-b:a", "192k", raw)
        else:
            print("Generating narration with Microsoft Edge TTS...", flush=True)
            run(PY, "-m", "edge_tts", "--voice", a.voice, "--rate=+8%", "--text", script,
                "--write-media", raw)
        run(PY, app, "voice", name, "--target", 3600)
        cache.write_text(key)
    check = run(PY, app, "check", name, capture=True)
    print(check, flush=True)
    if not check.strip().endswith("\n0 problem(s)"):
        sys.exit("Fix the staging issues in plan.json before rendering.")
    if a.action == "check":
        return
    effects(plan, clip)
    final = a.action == "final"
    run(PY, ENGINE / "bounce/tools/story_render.py", clip, "--jobs", a.jobs,
        "--quality", a.action, "--res", "1080x1920" if final else "540x960",
        "--samples", 24 if final else 8)
    video = EXPORTS / f"{a.name}-{a.action}.mp4"
    shutil.copy2(clip / "out.mp4", video)
    quality(video, clip)
    print("Video ready:", video)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, FileNotFoundError) as error:
        sys.exit(str(error))
    except subprocess.CalledProcessError as error:
        if error.stdout:
            print(error.stdout)
        sys.exit(f"Could not finish {Path(error.cmd[0]).name} (exit {error.returncode}). See above.")

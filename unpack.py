"""Restore all sources and assets from the private GitHub download. Preserve local edits."""
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
import hashlib
import json
import shutil
import tempfile

ROOT = Path(__file__).resolve().parent
PACKS = ROOT / "packages"
ALLOWED = {"earshot", "town-story-engine", "claude-animated-shorts", "projects", ".claude", "cartoon"}


def restore():
    if not (PACKS / "packages.json").is_file():
        if all((ROOT / name).is_dir() for name in ALLOWED):
            print("Project sources already present.")
            return
        raise SystemExit("Missing packages/packages.json. Download the entire repository ZIP.")
    packages = json.loads((PACKS / "packages.json").read_text(encoding="utf-8-sig"))
    count = 0
    for name, expected in packages.items():
        archive = PACKS / name
        if archive.resolve().parent != PACKS or not archive.is_file():
            raise SystemExit(f"Missing {name}. Download and extract the entire repository ZIP.")
        if hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
            raise SystemExit(f"Damaged download: {name}. Please extract a fresh copy.")
    for name in packages:
        with ZipFile(PACKS / name) as archive:
            for entry in archive.infolist():
                if entry.is_dir():
                    continue
                path = PurePosixPath(entry.filename)
                target = ROOT / path
                if (not path.parts or path.parts[0] not in ALLOWED or ".." in path.parts
                        or ":" in entry.filename or "\\" in entry.filename
                        or not target.resolve().is_relative_to(ROOT)):
                    raise SystemExit(f"Unexpected path in {name}: {entry.filename}")
                if target.exists():
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                with tempfile.TemporaryDirectory(dir=target.parent) as temp:
                    part = Path(temp) / "data"
                    with archive.open(entry) as data, part.open("wb") as out:
                        shutil.copyfileobj(data, out)
                    part.replace(target)
                count += 1
    print(f"Checked {len(packages)} archives. Restored {count} files. Kept existing files.")


if __name__ == "__main__":
    restore()

#!/usr/bin/env python3
"""Replace a local Pinny preview only after verifying its staged copy and backup."""
from datetime import datetime
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile

PREVIEW_ID = "com.tianruian.openshot.preview"


def verify(app):
    if app.is_symlink() or not app.is_dir():
        raise ValueError(f"Not a local app bundle: {app}")
    info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
    if info.get("CFBundleIdentifier") != PREVIEW_ID:
        raise ValueError(f"Not a Pinny preview: {app}")
    subprocess.run(["codesign", "--verify", "--deep", "--strict", app], check=True)


def install(staged, target, backups):
    verify(staged)
    with tempfile.TemporaryDirectory(prefix=".pinny-", dir=target.parent) as work:
        candidate = Path(work) / "Pinny.app"
        subprocess.run(["ditto", staged, candidate], check=True)
        verify(candidate)
        if not target.exists() and not target.is_symlink():
            candidate.rename(target)
            return
        verify(target)
        backups.mkdir(parents=True, exist_ok=True)
        folder = Path(tempfile.mkdtemp(prefix=datetime.now().strftime("%Y%m%d-%H%M%S-"), dir=backups))
        backup = folder / "Pinny.app.bak"
        subprocess.run(["ditto", target, backup], check=True)
        verify(backup)
        print(f"Previous version backed up to {backup}", flush=True)
        previous = Path(work) / "previous.app"
        target.rename(previous)
        try:
            candidate.rename(target)
        except BaseException:
            previous.rename(target)
            raise


if __name__ == "__main__":
    install(*(Path(arg) for arg in sys.argv[1:]))

#!/usr/bin/env python3
"""Package a Release Snapzy.app for public, ad-hoc distribution without installing it."""
import argparse
from pathlib import Path
import plistlib
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_ID = "io.github.realruian.Pinny"


def run(*args):
    subprocess.run(args, check=True)


def package(source, packages, output):
    info = plistlib.loads((source / "Contents/Info.plist").read_bytes())
    version = info["CFBundleShortVersionString"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version) or info["CFBundleExecutable"] != "Snapzy":
        raise ValueError("Expected a stable Snapzy Release build")
    if info.get("SUFeedURL") or (source / "Contents/Frameworks/Sparkle.framework").exists():
        raise ValueError("Refusing a build containing the upstream updater")
    output.mkdir(parents=True, exist_ok=True)
    dmg = output / f"Pinny-{version}.dmg"
    if dmg.exists():
        raise FileExistsError(dmg)
    with tempfile.TemporaryDirectory(dir=output) as work:
        stage = Path(work)
        app = stage / "Pinny.app"
        run("ditto", source, app)
        contents = app / "Contents"
        (contents / "MacOS/Snapzy").rename(contents / "MacOS/Pinny")
        info.update(CFBundleIdentifier=PUBLIC_ID, CFBundleDisplayName="Pinny",
                    CFBundleName="Pinny", CFBundleExecutable="Pinny")
        (contents / "Info.plist").write_bytes(plistlib.dumps(info))
        notices = contents / "Resources/Licenses"
        notices.mkdir(exist_ok=True)
        for name, path in {
            "Pinny": ROOT / "LICENSE",
            "GRDB": packages / "GRDB.swift/LICENSE",
            "Swift-WebP": packages / "Swift-WebP/LICENSE",
            "libwebp": packages / "libwebp-Xcode/libwebp/COPYING",
            "libwebp-PATENTS": packages / "libwebp-Xcode/libwebp/PATENTS",
        }.items():
            shutil.copyfile(path, notices / (name + ".txt"))
        run("codesign", "--force", "--sign", "-", "--timestamp=none", app)
        run("codesign", "--verify", "--deep", "--strict", app)
        (stage / "Applications").symlink_to("/Applications")
        run("hdiutil", "create", "-volname", "Pinny", "-srcfolder", stage, "-format", "UDZO", dmg)
    run("hdiutil", "verify", dmg)
    print(dmg)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Built Release Snapzy.app")
    parser.add_argument("packages", type=Path, help="SwiftPM checkouts directory")
    parser.add_argument("--output", type=Path, default=ROOT / "build/dist")
    args = parser.parse_args()
    package(args.source, args.packages, args.output)

#!/usr/bin/env python3
# SPDX-FileCopyrightText: The NyquistOS Project
# SPDX-License-Identifier: Apache-2.0
"""Publishes a signed NyquistOS build for over-the-air updates.

    tools/publish.py <release directory> <notes file>

The release directory is what nyquist-sign.sh leaves: ota.zip, img.zip,
signed-target_files.zip and verify.txt. The notes file is Markdown, the
build's entry in <device>/CHANGELOG.md and its GitHub release notes.

Steps, stopping at the first failure:
 1. Check the build: verify.txt passed, a RELEASE build, an A/B package for a
    device that has a directory here, newer than every build listed.
 2. Create the GitHub release <ro.lineage.version> with the package as
    nyquistos-<ro.lineage.version>.zip and the factory images (fastboot
    update) as nyquistos-<ro.lineage.version>-img.zip.
 3. Fetch the payload metadata through the asset URL with a range request,
    as the Updater does, and compare it with the package.
 4. Add the build to <device>/release.json and its notes to
    <device>/CHANGELOG.md, commit, and push (a fast-forward).
"""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

REPO = "NyquistOS/OTA"
TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def die(msg):
    sys.exit(f"publish: {msg}")


def run(*args, **kw):
    return subprocess.run(args, check=True, text=True, **kw)


def props(text):
    out = {}
    for line in text.splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def main():
    if len(sys.argv) != 3:
        die(__doc__.strip().splitlines()[2].strip())
    rel, notes_path = sys.argv[1:]
    ota = os.path.join(rel, "ota.zip")
    img = os.path.join(rel, "img.zip")
    tf_path = os.path.join(rel, "signed-target_files.zip")
    notes = open(notes_path).read().strip()
    if not notes:
        die("the notes are empty")

    # 1. The build.
    with open(os.path.join(rel, "verify.txt")) as f:
        if f.read().rstrip().splitlines()[-1] != "All checks passed.":
            die("verify.txt does not end with \"All checks passed.\"")
    with zipfile.ZipFile(tf_path) as tf:
        product = props(tf.read("PRODUCT/etc/build.prop").decode())
    version = product["ro.lineage.version"]
    build_version = product["ro.lineage.build.version"]
    rtype = product["ro.lineage.releasetype"]
    if rtype != "RELEASE":
        die(f"{version} is a {rtype} build")
    with zipfile.ZipFile(ota) as z:
        meta = props(z.read("META-INF/com/android/metadata").decode())
        info = z.getinfo("payload_metadata.bin") if "payload_metadata.bin" in z.namelist() else None
    if meta.get("ota-type") != "AB":
        die("not an A/B package")
    device = meta["pre-device"]
    ddir = os.path.join(TOP, device)
    if not os.path.isdir(ddir):
        die(f"no directory for device {device}")
    list_path = os.path.join(ddir, rtype.lower() + ".json")
    builds = json.load(open(list_path))
    datetime = int(meta["post-timestamp"])
    if any(b["datetime"] >= datetime for b in builds):
        die(f"{version} is not newer than every build in {device}/{rtype.lower()}.json")
    if run("git", "-C", TOP, "status", "--porcelain", capture_output=True).stdout:
        die("the repository has uncommitted changes")
    run("git", "-C", TOP, "pull", "--ff-only", "--quiet")

    ranges = {}
    for token in meta["ota-property-files"].split(","):
        name, off, size = token.strip().split(":")
        ranges[name] = (int(off), int(size))
    off, size = ranges["payload_metadata.bin"]
    with open(ota, "rb") as f:
        f.seek(off)
        payload_metadata = f.read(size)

    h = hashlib.sha256()
    with open(ota, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    sha256 = h.hexdigest()
    fsize = os.path.getsize(ota)
    filename = f"nyquistos-{version}.zip"
    print(f"{filename}: {fsize} bytes, sha256 {sha256}")
    with zipfile.ZipFile(img) as z:
        if "fastboot-info.txt" not in z.namelist():
            die("img.zip has no fastboot-info.txt")
    img_filename = f"nyquistos-{version}-img.zip"
    img_size = os.path.getsize(img)

    # 2. The release.
    with tempfile.TemporaryDirectory(dir=rel) as tmp:
        asset = os.path.join(tmp, filename)
        os.link(ota, asset)
        img_asset = os.path.join(tmp, img_filename)
        os.link(img, img_asset)
        notes_file = os.path.join(tmp, "notes.md")
        with open(notes_file, "w") as f:
            f.write(notes + "\n")
        run("gh", "release", "create", version, asset, img_asset, "--repo", REPO,
            "--title", f"{version}", "--notes-file", notes_file)
    assets = json.loads(run("gh", "release", "view", version, "--repo", REPO,
                            "--json", "assets", capture_output=True).stdout)["assets"]
    asset = next((a for a in assets if a["name"] == filename), None)
    if asset is None or asset["size"] != fsize:
        die(f"the release {version} does not hold {filename} of {fsize} bytes")
    if not any(a["name"] == img_filename and a["size"] == img_size for a in assets):
        die(f"the release {version} does not hold {img_filename} of {img_size} bytes")
    url = asset["url"]
    if url != f"https://github.com/{REPO}/releases/download/{version}/{filename}":
        die(f"unexpected asset URL {url}")

    # 3. A range request, as the Updater makes for the payload metadata.
    req = urllib.request.Request(url, headers={"Range": f"bytes={off}-{off + size - 1}"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        if resp.status != 206 or resp.read() != payload_metadata:
            die(f"{url} does not serve the payload metadata with a range request")
    print(f"{url}: range requests served")

    # 4. The list and the changelog.
    builds.insert(0, {
        "datetime": datetime,
        "files": [{
            "filename": filename,
            "os_patch_level": meta["post-security-patch-level"],
            "os_sdk_level": int(meta["post-sdk-level"]),
            "ota_property_files": meta["ota-property-files"],
            "sha256": sha256,
            "size": fsize,
            "url": url,
        }],
        "type": rtype.lower(),
        "version": build_version,
    })
    with open(list_path, "w") as f:
        json.dump(builds, f, indent=2)
        f.write("\n")
    log_path = os.path.join(ddir, "CHANGELOG.md")
    head, _, rest = open(log_path).read().partition("\n\nNewest first.\n")
    with open(log_path, "w") as f:
        f.write(f"{head}\n\nNewest first.\n\n## {version}\n\n{notes}\n{rest}")
    run("git", "-C", TOP, "add", list_path, log_path)
    run("git", "-C", TOP, "commit", "--quiet", "-s", "-m", f"{device}: {version}")
    run("git", "-C", TOP, "push", "--quiet", "origin", "HEAD:main")
    print(f"published {version} in {device}/{rtype.lower()}.json")


if __name__ == "__main__":
    main()

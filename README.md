# NyquistOS OTA

The updates of NyquistOS, as the system's Updater app reads them.

For each device and release type, `<device>/<type>.json` lists the builds
that can be installed over the air, newest first, in the format the
LineageOS Updater expects (see its `README.md`):

```json
[
  {
    "datetime": 1797473151,
    "files": [
      {
        "filename": "nyquistos-24.0-20261217-RELEASE-p30.zip",
        "os_patch_level": "2026-12-01",
        "os_sdk_level": 37,
        "ota_property_files": "payload_metadata.bin:4119:42311,payload.bin:...",
        "sha256": "...",
        "size": 1097132502,
        "url": "https://github.com/NyquistOS/OTA/releases/download/24.0-20261217-RELEASE-p30/nyquistos-24.0-20261217-RELEASE-p30.zip"
      }
    ],
    "type": "release",
    "version": "24.0"
  }
]
```

The Updater fetches
`https://raw.githubusercontent.com/NyquistOS/OTA/main/{device}/{type}.json`
(set in each device's `UpdaterResP30`-style overlay) and offers the builds
newer than the running one. The OTA packages are assets of this
repository's GitHub releases, one release per build, tagged with the build's
`ro.lineage.version`, next to the build's factory images
(`nyquistos-<version>-img.zip`, for `fastboot update`).

Each `<device>/` also has a `CHANGELOG.md` (the Updater's changelog link)
and a `README.md` (the page the Updater links to when it cannot install an
update itself).

## Publishing a build

Builds are signed with the owner's keys first (`nyquist-sign.sh`, which
leaves `signed-target_files.zip`, `img.zip`, `ota.zip` and `verify.txt` in
a release directory). Then, from a clone of this repository:

    tools/publish.py <release directory> <notes file>

It checks that the build verified and is a release build for a device this
repository serves, uploads the OTA package and the factory images as a GitHub
release, checks that
the asset is served with range requests (the Updater reads the payload
metadata that way), and only then adds the build to `<device>/<type>.json`
and its notes to `<device>/CHANGELOG.md`, commits and pushes. A build that
fails any step is never listed.

Every package is signed with the owner's release key: a device installs
only packages signed with the key its own build trusts.

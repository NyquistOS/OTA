# ZAQE P30 updates

NyquistOS on the ZAQE P30 updates itself with A/B (seamless) updates: the
Updater downloads a build listed in `release.json` and installs it to the
inactive slot while the system runs, together with the bootloaders (`lk`,
`tee`) that boot it. The next reboot starts the new build; if it fails to
boot, the device falls back to the previous slot.

The Updater cannot install:

- an older build than the running one (a downgrade), nor one for an older
  Android version;
- a build signed with other keys: moving from a development (test-keys)
  build to a release build, or back, means flashing the factory images
  with `fastboot` and wiping the data (below).

## Factory images

Each release also has the build's factory images,
`nyquistos-<version>-img.zip`. To flash them, start the device in fastboot
mode (hold Play/Pause while powering it on, or run `adb reboot bootloader`)
and run:

    fastboot update nyquistos-<version>-img.zip

It flashes the active slot: its bootloaders and firmware first, then
Android, partly from the bootloader and partly from fastbootd (recovery),
which it restarts into on its own. The data is kept; add `-w` to wipe it,
as a change of keys needs.

### From 24.0-20261216-RELEASE-p30

That first release cannot install updates over the air, and its bootloader
cannot run `fastboot update`. Update the bootloader first, from the new
release's factory images:

    unzip nyquistos-<version>-img.zip lk.img
    fastboot flash lk lk.img
    fastboot reboot bootloader
    fastboot update nyquistos-<version>-img.zip

The data is kept, and updates install over the air from then on.

Report problems at
https://github.com/NyquistOS/android_device_zaqe_p30/issues.

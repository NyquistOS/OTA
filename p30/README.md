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
  (`img.zip` of the release) with `fastboot` and wiping the data.

Report problems at
https://github.com/NyquistOS/android_device_zaqe_p30/issues.

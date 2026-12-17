# ZAQE P30 changelog

Newest first.

## 24.0-20261217-RELEASE-p30

Over-the-air updates now install and boot on both slots, and the factory
images flash with `fastboot update`.

- Updates install to the other slot and start from it. Each update now also
  carries that slot's preloader, bootloaders and firmware; before, the
  second slot started without graphics or USB.
- The factory images are attached to this release
  (`nyquistos-24.0-20261217-RELEASE-p30-img.zip`). `fastboot update`
  flashes them to the active slot, bootloaders and firmware included, and
  keeps the data.

Coming from 24.0-20261216-RELEASE-p30? That build cannot update over the
air. Flash this release's factory images once, keeping your data, as the
[device page](https://github.com/NyquistOS/OTA/blob/main/p30/README.md#from-240-20261216-release-p30)
explains. Updates install over the air from then on.

## 24.0-20261216-RELEASE-p30

Withdrawn: it cannot update over the air. Install 24.0-20261217-RELEASE-p30
instead.

The first NyquistOS release for the ZAQE P30, on the Android Common Kernel
(Linux 6.18) with LineageOS 24.0 (Android 17) and the December 2026
security patch level (2026-12-01).

- Hardware video decoding: H.264, HEVC (Main, up to 1080p) and MPEG-2, through
  Codec2.
- USB: faster, more reliable transfers to a computer; the screen turns on
  when a charger or cable is plugged in or removed.
- Wi-Fi follows the regulatory rules of the country it is used in.
- Over-the-air updates from this page, signed with the NyquistOS release key.

# Installing hopebreakerOS on a Galaxy Tab A7 Lite (SM-T220 / SM-T225)

> Everything on the tablet gets wiped. Back up your files first. Flashing trips Knox permanently.
> Device must use **arm64 `b` GSIs, Android 14 only**.

## You need

- Windows PC, USB cable
- Odin3 (patched), Samsung USB drivers, Google USB driver, ADB & Fastboot
- Stock Android 14 firmware for your exact model (BL / AP / CSC from samfw.com) — e.g. `T220XXSAEYE4`
- `vbmeta_disabled.tar`, `up_param.tar`, TWRP `TWRP_v2.2_gta7lite.tar` + `fbe_disabler_gta7lite.zip`
- LineageOS 21 GSI by AndyYan: `lineage-21.0-…-arm64_bgN-signed.img.gz` (unpack to `.img`)
- Magisk APK from github.com/topjohnwu/Magisk/releases

## 1. Stock firmware
Download mode: tablet off → hold **Vol+ and Vol−** → plug the cable → tap **Vol+**.
Odin: BL, AP, CSC (**not** HOME_CSC) → Start → PASS.

## 2. Bootloader
Developer options must show OEM unlocking, and the download screen must say `OEM LOCK: OFF`.

## 3. vbmeta
Odin → Reset → `vbmeta_disabled.tar` in AP → Start. Recovery opens (it may say it can't load Android — normal) → Factory data reset.

## 4. TWRP + FBE disabler
Odin → Reset → TWRP tar in AP → hold **Power + Vol+** and press Start, keep holding until the logo.
TWRP → Advanced → ADB Sideload → `adb sideload fbe_disabler_gta7lite.zip`
Wipe → **Format Data** → `yes`. Reboot → Fastboot.

If `fastboot devices` is empty: Device Manager → update driver → *browse my computer* → the
**unpacked** Google USB driver folder.

## 5. up_param
```
fastboot flash up_param up_param.tar
```
(Later you can flash `up_param_hopebreaker.tar` the same way for the crystal splash.)

## 6. LineageOS GSI
```
fastboot erase system
fastboot delete-logical-partition product
fastboot flash system lineage-21.0-…-arm64_bgN-signed.img
```
`Error reading sparse file` = broken image, unpack the `.gz` again and repeat from `erase`.
`no link` = cable/connection dropped, reconnect and repeat.
Then Recovery → Format Data → Reboot System. First boot takes a few minutes.

## 7. Magisk (root)
1. Pull `boot.img` out of the stock AP: `boot.img.lz4` → decompress with a real lz4 tool
   (7-Zip ZS reported a CRC error on Samsung's lz4 — don't trust that output).
2. Install the Magisk APK, *Install → Select and patch a file* → `boot.img`.
3. TWRP → **Backup → Boot** first. Then Install → Install Image → `magisk_patched-….img` → Boot.
4. **Then Format Data again.**

### Why step 4 matters (the bootloop)
Without it the tablet loops right after the lock screen. logcat shows:
```
FATAL EXCEPTION IN SYSTEM PROCESS: android.display
IllegalStateException: Failed to decrypt blob
SyntheticPasswordCrypto ... INVALID_KEY_BLOB
```
The lock-screen keys were created by the TEE under the original boot image; after swapping in the
patched boot they can't be decrypted and `system_server` crashes. Formatting Data recreates the keys
under the new boot image. (Restoring the old boot later has the same effect in reverse.)

Capture logs during a bootloop (PowerShell):
```
while ($true) { adb wait-for-device; adb logcat -b all >> bootloop.txt }
```

## 8. hopebreakerOS modules
Magisk → Modules → Install from storage:
`hopebreaker-bootanim-magisk.zip`, `hopebreaker-ui-magisk.zip`, `hopebreaker-sounds-magisk.zip`,
`hopebreaker-font-magisk.zip`, `hopebreaker-lockscreen-magisk.zip` → reboot.
Lock screen wallpaper: Gallery → Pictures/hopebreakerOS → `wallpaper_lock.png` → set as lock screen.

Icon pack: install Lawnchair (github.com/LawnchairLauncher/lawnchair), set it as Home app, install
`hopebreakerOS-Icons.apk`, then Lawnchair settings → Theme → Icon style → Icon pack.

## Undo
- A module: remove it in Magisk, or TWRP → Advanced → Terminal → `rm -rf /data/adb/modules/<id>`
  (`hopebreaker_bootanim`, `hopebreaker_ui`, `hopebreaker_sounds`, `hopebreaker_font`, `hopebreaker_lockscreen`).
- Splash: flash the original `up_param.tar` again.
- Everything: Odin + stock firmware.

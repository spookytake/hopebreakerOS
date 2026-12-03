<div align="center">

# hopebreakerOS

**A PS1 × late-90s anime themed Android, built on LineageOS 21 for the Samsung Galaxy Tab A7 Lite.**

`起動` · `hope = NULL` · `PRESS ⓧ TO CONTINUE`

<img src="docs/img/boot.gif" width="300" alt="hopebreakerOS boot animation">

</div>

---

hopebreakerOS turns a stock LineageOS 21 GSI into a monochrome, CRT-flavoured system:
every asset — the boot animation, its soundtrack, the bootloader splash, the system
sounds, the wallpapers and the pixel icon pack — is **generated from code** in this repo.
No samples, no ripped frames, no third-party logos.

## What's inside

| | |
|---|---|
| **Boot animation** | Static → spinning low-poly crystal (PS1 style) → anime title card `HOPE / BREAKER 起動` → corrupted error log (`bad expression: hope = NULL`) → red flood → silence → the crystal returns. CRT scanlines, RGB split, 64-colour ordered dither. |
| **Boot sound** | Synthesized and frame-synced: sub swell, crystal chime arpeggio, pitch-drop **BOOM** on the title card, error beeps per log line, noise wall, hard cut to silence. |
| **Bootloader splash** | Replaces the Samsung logo in `up_param` with the same crystal, in the exact spot where the animation starts. |
| **UI overlays** | RRO overlays: zero corner radius on dialogs, buttons, QS tiles, notifications, sliders, widgets; square icon mask; monochrome dark theme; default wallpaper. |
| **System sounds** | 8-bit lock/unlock, keyboard ticks, camera shutter, charging, low battery + `hb_signal`, `hb_crystal`, `hb_bad_expression`, `hb_call`, `hb_wake`. |
| **Font** | System font → Anonymous Pro (monospace, Cyrillic) for a terminal look. |
| **Lock screen** | Clock and headlines in Gamestation Display (registered as a system font family), `PRESS [X] TO CONTINUE` instead of “swipe up to open”, `87% // CHARGING`, `bad expression: try again`. |
| **Icon pack** | 18 hand-mapped 16×16 1-bit icons, one red accent pixel each, for Lawnchair / Nova-compatible launchers. |

<p>
<img src="docs/img/splash.png" width="180" alt="bootloader splash">
<img src="docs/img/wallpapers.png" width="460" alt="wallpapers">
</p>
<img src="docs/img/lockscreen_mock.png" width="220" alt="lock screen mockup">
<img src="docs/img/icons.png" width="640" alt="icon pack">

## Repo layout

```
boot/         make_boot.py (frames + bootanimation.zip), make_sound.py (boot soundtrack)
splash/       make_splash.py  — patches YOUR up_param.tar (Samsung images are not in this repo)
wallpapers/   make_wallpaper.py
icons/        make_icons.py (16×16 glyph bitmaps) + icon pack manifest
overlays/     framework, SystemUI and lock screen RRO sources
sounds/       make_sounds.py — UI sounds, notification, ringtone, alarm
magisk/       module templates (module.prop, customize/service/post-fs-data scripts)
fonts/        Gamestation, Noto Serif CJK (subset), Anonymous Pro, DejaVu Sans Mono + licenses
docs/         style guide, install guide, previews
build.sh      builds everything into dist/
```

## Build

```bash
pip install pillow numpy scipy          # plus ffmpeg (libvorbis), zip, a JDK
export ANDROID_BUILD_TOOLS=~/Android/Sdk/build-tools/34.0.0
export ANDROID_JAR=~/Android/Sdk/platforms/android-34/android.jar
export UP_PARAM=/path/to/your/up_param.tar   # optional, for the bootloader splash
./build.sh
```

`dist/` then contains five Magisk modules, the icon pack APK and (optionally) the patched `up_param`.
The first run creates a local signing key `hopebreaker.jks` — it is git-ignored, keep it to sign updates.

## Install

Full step-by-step guide (stock firmware → TWRP → LineageOS GSI → Magisk → modules), including the
Samsung keystore bootloop and how it was fixed: **[docs/INSTALL.md](docs/INSTALL.md)**.

Short version, on a rooted LineageOS 21 GSI:

1. Magisk → Modules → install `hopebreaker-bootanim`, `-ui`, `-sounds`, `-font`, `-lockscreen` → reboot.
2. Install `hopebreakerOS-Icons.apk`, set it in Lawnchair → Theme → Icon style → Icon pack.
3. Optional: `fastboot flash up_param up_param_hopebreaker.tar` for the bootloader splash.

Every module can be removed from Magisk (or from TWRP: `rm -rf /data/adb/modules/<id>`).

## Design

The visual rules live in [docs/styleguide](docs/styleguide/STYLEGUIDE.md): monochrome first, one red
signal colour, no rounded corners, no blur, pixel-exact scaling, own assets only.

## Status / roadmap

- [x] Boot animation + boot sound
- [x] Bootloader splash
- [x] Square UI, monochrome theme, wallpapers
- [x] System sounds, terminal font, icon pack
- [x] Lock screen clock & texts
- [ ] Build from source (LineageOS 21 / TrebleDroid tree) with everything baked in — no Magisk, no third-party launcher

## Credits & licenses

- Code in this repository: MIT, see [LICENSE](LICENSE).
- Fonts keep their own licenses (SIL OFL / Bitstream Vera), see [fonts/](fonts/).
- Built on [LineageOS](https://lineageos.org) GSI builds by AndyYan, TWRP for gta7lite by Zillion,
  the XDA install guide by GraphicHealer, and [Magisk](https://github.com/topjohnwu/Magisk).
- Not affiliated with Samsung, Google, Sony or LineageOS. Flashing custom firmware trips Knox and can
  brick your device — you do it at your own risk.

<div align="center"><sub>made by <a href="https://github.com/spookytake">spookytake</a></sub></div>

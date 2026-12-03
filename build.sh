#!/usr/bin/env bash
# hopebreakerOS — build every asset and package the Magisk modules into dist/
#
# needs: python3 (pillow, numpy, scipy), ffmpeg with libvorbis, zip, java
# for overlays + icon pack also:
#   ANDROID_BUILD_TOOLS=/path/to/build-tools/34.0.0   (aapt2, zipalign, apksigner)
#   ANDROID_JAR=/path/to/platforms/android-34/android.jar
# optional: UP_PARAM=/path/to/your/original/up_param.tar  (bootloader splash)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
DIST="$ROOT/dist"
WORK="$ROOT/build"
rm -rf "$DIST" "$WORK"; mkdir -p "$DIST" "$WORK"

step() { printf '\n== %s\n' "$1"; }

step "boot animation + boot sound"
python3 "$ROOT/boot/make_sound.py"
python3 "$ROOT/boot/make_boot.py"

step "system sounds"
python3 "$ROOT/sounds/make_sounds.py"

step "wallpapers"
python3 "$ROOT/wallpapers/make_wallpaper.py"

step "icon tiles"
python3 "$ROOT/icons/make_icons.py"

if [[ -n "${UP_PARAM:-}" ]]; then
  step "bootloader splash (up_param)"
  python3 "$ROOT/splash/make_splash.py" "$UP_PARAM"
  cp "$ROOT/splash/up_param_hopebreaker.tar" "$DIST/"
fi

# ---------------------------------------------------------------- APKs
build_apk() {  # $1 name  $2 manifest  $3 res dir  $4 out.apk  [$5 assets dir]  $6 target sdk
  local bt="$ANDROID_BUILD_TOOLS" d="$WORK/apk-$1"
  mkdir -p "$d"
  "$bt/aapt2" compile --dir "$3" -o "$d/res.zip"
  local extra=(); [[ -n "${5:-}" ]] && extra=(-A "$5")
  "$bt/aapt2" link -o "$d/u.apk" -I "$ANDROID_JAR" --manifest "$2" "${extra[@]}" \
      --min-sdk-version 26 --target-sdk-version "$6" --version-code 1 --version-name 1.0 "$d/res.zip"
  "$bt/zipalign" -f -p 4 "$d/u.apk" "$d/a.apk"
  "$bt/apksigner" sign --ks "$KEYSTORE" --ks-pass pass:hopebreaker --key-pass pass:hopebreaker \
      --v4-signing-enabled false --out "$4" "$d/a.apk"
}

if [[ -n "${ANDROID_BUILD_TOOLS:-}" && -n "${ANDROID_JAR:-}" ]]; then
  KEYSTORE="$ROOT/hopebreaker.jks"   # local signing key, never committed
  if [[ ! -f "$KEYSTORE" ]]; then
    keytool -genkeypair -keystore "$KEYSTORE" -storepass hopebreaker -keypass hopebreaker \
      -alias hb -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=spookytake, O=hopebreakerOS"
  fi
  step "overlays"
  # framework overlay also ships the default wallpaper
  FWRES="$WORK/fw-res"; cp -r "$ROOT/overlays/framework/res" "$FWRES"
  for q in drawable-nodpi drawable-sw600dp-nodpi drawable-sw720dp-nodpi; do
    mkdir -p "$FWRES/$q"; cp "$ROOT/wallpapers/wallpaper_main.png" "$FWRES/$q/default_wallpaper.png"
  done
  # target sdk 28 on purpose: preinstalled legacy overlays may touch non-overlayable framework values
  build_apk framework "$ROOT/overlays/framework/AndroidManifest.xml" "$FWRES" "$WORK/HopebreakerFramework.apk" "" 28
  build_apk systemui "$ROOT/overlays/systemui/AndroidManifest.xml" "$ROOT/overlays/systemui/res" "$WORK/HopebreakerSystemUI.apk" "" 28
  build_apk lockscreen-systemui "$ROOT/overlays/lockscreen-systemui/AndroidManifest.xml" "$ROOT/overlays/lockscreen-systemui/res" "$WORK/HopebreakerLockscreen.apk" "" 28
  build_apk lockscreen-framework "$ROOT/overlays/lockscreen-framework/AndroidManifest.xml" "$ROOT/overlays/lockscreen-framework/res" "$WORK/HopebreakerFonts.apk" "" 28
  step "icon pack"
  build_apk icons "$ROOT/icons/AndroidManifest.xml" "$ROOT/icons/pack/res" "$DIST/hopebreakerOS-Icons.apk" "$ROOT/icons/pack/assets" 34
else
  echo "!! ANDROID_BUILD_TOOLS / ANDROID_JAR not set: skipping overlays and icon pack"
fi

# ---------------------------------------------------------------- Magisk modules
module() {  # $1 template dir name  $2 output zip ; payload is staged in $WORK/mod-$1
  local d="$WORK/mod-$1"
  mkdir -p "$d"
  cp -r "$ROOT/magisk/common/META-INF" "$d/"
  cp "$ROOT/magisk/$1/"* "$d/"
  chmod 755 "$d"/*.sh
  (cd "$d" && zip -qr9 "$DIST/$2" .)
}

step "magisk: boot animation"
for p in system/media system/product/media; do
  mkdir -p "$WORK/mod-boot/$p"; cp "$ROOT/boot/bootanimation.zip" "$WORK/mod-boot/$p/"
done
module boot hopebreaker-bootanim-magisk.zip

if [[ -f "$WORK/HopebreakerFramework.apk" ]]; then
  step "magisk: ui"
  o="$WORK/mod-ui/system/product/overlay"; mkdir -p "$o" "$WORK/mod-ui/wallpapers"
  cp "$WORK/HopebreakerFramework.apk" "$WORK/HopebreakerSystemUI.apk" "$o/"
  cp "$ROOT/wallpapers/"wallpaper_*.png "$WORK/mod-ui/wallpapers/"
  module ui hopebreaker-ui-magisk.zip
fi

if [[ -f "$WORK/HopebreakerLockscreen.apk" ]]; then
  step "magisk: lock screen"
  o="$WORK/mod-lockscreen/system/product/overlay"; mkdir -p "$o"
  cp "$WORK/HopebreakerLockscreen.apk" "$WORK/HopebreakerFonts.apk" "$o/"
  cp "$ROOT/fonts/GamestationDisplay-zexG.otf" "$WORK/mod-lockscreen/HopebreakerDisplay.otf"
  cp "$ROOT/fonts/OFL-Gamestation.txt" "$WORK/mod-lockscreen/"
  module lockscreen hopebreaker-lockscreen-magisk.zip
fi

step "magisk: sounds"
for p in system/product/media/audio system/media/audio; do
  mkdir -p "$WORK/mod-sounds/$p"; cp -r "$ROOT/sounds/out/"* "$WORK/mod-sounds/$p/"
done
module sounds hopebreaker-sounds-magisk.zip

step "magisk: font"
f="$WORK/mod-font/system/fonts"; mkdir -p "$f"
cp "$ROOT/fonts/AnonymousPro-Regular.ttf" "$f/Roboto-Regular.ttf"
cp "$ROOT/fonts/AnonymousPro-Italic.ttf" "$f/Roboto-Italic.ttf"
cp "$ROOT/fonts/AnonymousPro-Regular.ttf" "$f/RobotoStatic-Regular.ttf"
cp "$ROOT/fonts/OFL-AnonymousPro.txt" "$WORK/mod-font/"
module font hopebreaker-font-magisk.zip

step "done"
ls -la "$DIST"

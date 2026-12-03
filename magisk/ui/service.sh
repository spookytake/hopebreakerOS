#!/system/bin/sh
# runs after every boot; applies the theme only once so the user can change it later
MODDIR=${0%/*}
until [ "$(getprop sys.boot_completed)" = "1" ]; do sleep 2; done
sleep 5
if [ ! -f "$MODDIR/.applied" ]; then
  settings put secure theme_customization_overlay_packages '{"android.theme.customization.theme_style":"MONOCHROMATIC","android.theme.customization.color_source":"preset"}'
  cmd uimode night yes
  mkdir -p /sdcard/Pictures/hopebreakerOS
  cp "$MODDIR"/wallpapers/*.png /sdcard/Pictures/hopebreakerOS/
  touch "$MODDIR/.applied"
fi

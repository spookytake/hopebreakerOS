#!/system/bin/sh
# once: drop the current wallpaper so Android falls back to the default one,
# which our framework overlay replaces with the hopebreakerOS wallpaper
MODDIR=${0%/*}
if [ ! -f "$MODDIR/.wallpaper_reset" ]; then
  rm -f /data/system/users/0/wallpaper /data/system/users/0/wallpaper_orig \
        /data/system/users/0/wallpaper_lock /data/system/users/0/wallpaper_lock_orig \
        /data/system/users/0/wallpaper_info.xml
  touch "$MODDIR/.wallpaper_reset"
fi

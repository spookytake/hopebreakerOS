#!/system/bin/sh
# once: make hb_signal / hb_call / hb_wake the default tones
MODDIR=${0%/*}
[ -f "$MODDIR/.applied" ] && exit 0
until [ "$(getprop sys.boot_completed)" = "1" ]; do sleep 2; done
sleep 20
pick() {  # $1 file name -> content uri from the internal media store
  id=$(content query --uri content://media/internal/audio/media --projection _id \
       --where "_display_name='$1'" 2>/dev/null | sed -n 's/.*_id=\([0-9]*\).*/\1/p' | head -1)
  [ -n "$id" ] && echo "content://media/internal/audio/media/$id"
}
n=$(pick hb_signal.ogg); r=$(pick hb_call.ogg); a=$(pick hb_wake.ogg)
[ -n "$n" ] && settings put system notification_sound "$n"
[ -n "$r" ] && settings put system ringtone "$r"
[ -n "$a" ] && settings put system alarm_alert "$a"
[ -n "$n" ] && touch "$MODDIR/.applied"

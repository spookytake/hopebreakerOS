ui_print "- hopebreakerOS: lock screen"
# register Gamestation Display as font family "hopebreaker-display"
SRC=/system/etc/fonts.xml
mkdir -p "$MODPATH/system/etc" "$MODPATH/system/fonts"
mv "$MODPATH/HopebreakerDisplay.otf" "$MODPATH/system/fonts/HopebreakerDisplay.otf"
if [ -f "$SRC" ] && grep -q '</familyset>' "$SRC"; then
  if grep -q 'hopebreaker-display' "$SRC"; then
    cp "$SRC" "$MODPATH/system/etc/fonts.xml"
  else
    sed 's#</familyset>#    <family name="hopebreaker-display">\
        <font weight="400" style="normal">HopebreakerDisplay.otf</font>\
    </family>\
</familyset>#' "$SRC" > "$MODPATH/system/etc/fonts.xml"
  fi
  ui_print "- font family registered"
else
  ui_print "! fonts.xml not found: clock keeps the system font"
fi
set_perm_recursive "$MODPATH/system" 0 0 0755 0644

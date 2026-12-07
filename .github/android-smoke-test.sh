#!/usr/bin/env bash
# Installs the APK on the emulator, starts it, and reports what happened as
# workflow annotations (readable on the run page even without the raw log).
set -u
APK=$(ls apk/*x86_64*.apk apk/*.apk 2>/dev/null | head -1)
PKG=io.github.youssefbouhaous.amiralandalus
echo "Installing $APK"
adb install -r "$APK" || { echo "::error::adb install failed"; exit 1; }
adb logcat -c
adb shell am start -n "$PKG/org.kivy.android.PythonActivity"
sleep 75
adb logcat -d > logcat.txt
adb exec-out screencap -p > screen.png || true
if adb shell pidof "$PKG" >/dev/null; then STATE=running; else STATE=stopped; fi
echo "App state after 75 s: $STATE"
grep -E "python|Python|SDL|AndroidRuntime|FATAL|DEBUG|linker|dlopen|Traceback|Error|amiralandalus" logcat.txt \
  | grep -vE "chatty|GnssHAL|NetworkMonitor" > relevant.txt || true
echo "::notice title=App state::$STATE after 75 s"
# Annotations: at most 10 per step, so send the last 400 lines in 10 parts.
tail -n 400 relevant.txt | split -l 40 - part_
for part in part_*; do
  [ -f "$part" ] || continue
  body=$(sed 's/%/%25/g' "$part" | sed ':a;N;$!ba;s/\n/%0A/g')
  echo "::warning title=logcat $part::$body"
done
[ "$STATE" = running ]
